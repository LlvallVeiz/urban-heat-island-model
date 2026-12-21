"""Diurnal-cycle simulation over the city grid plus a rural reference cell."""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from .atmosphere import forcing_series
from .config import SimulationConfig
from .constants import CELSIUS_TO_KELVIN
from .energy import closure_residual, step_temperature
from .landcover import CLASS_NAMES, RURAL_REFERENCE, SurfaceParams, default_params
from .metrics import series_stats, uhi_stats

SNAPSHOT_HOURS = (6.0, 10.0, 15.0, 18.0, 22.0)


@dataclass
class SimulationResult:
    scenario: str
    config: SimulationConfig
    grid: np.ndarray
    hours: np.ndarray                      # analysis-day sample hours
    city_mean_c: np.ndarray                # city-mean surface T per sample
    rural_c: np.ndarray                    # rural-reference surface T
    air_temp_c: np.ndarray
    class_mean_c: dict[str, np.ndarray]    # per-class mean surface T series
    snapshots_c: dict[float, np.ndarray]   # hour -> full temperature grid (C)
    max_closure_residual_wm2: float
    peak_flux_means_wm2: dict[str, float] = field(default_factory=dict)

    @property
    def uhi_c(self) -> np.ndarray:
        return self.city_mean_c - self.rural_c

    def summary(self) -> dict:
        stats = series_stats(self.hours, self.city_mean_c)
        stats.update(uhi_stats(self.uhi_c))
        stats["scenario"] = self.scenario
        stats["rural_mean_c"] = float(np.mean(self.rural_c))
        stats["rural_max_c"] = float(np.max(self.rural_c))
        stats["class_daily_mean_c"] = {
            name: float(np.mean(series)) for name, series in self.class_mean_c.items()
        }
        stats["class_peak_c"] = {
            name: float(np.max(series)) for name, series in self.class_mean_c.items()
        }
        stats["max_closure_residual_wm2"] = self.max_closure_residual_wm2
        return stats


def _param_arrays(grid: np.ndarray, params: dict[str, SurfaceParams],
                  wind_factor: float) -> dict[str, np.ndarray]:
    arrays: dict[str, np.ndarray] = {}
    fields = ("albedo", "emissivity", "et_fraction", "heat_capacity",
              "convective_coeff", "anthropogenic_peak")
    for f in fields:
        lut = np.array([getattr(params[name], f) for name in CLASS_NAMES], dtype=float)
        arrays[f] = lut[grid]
    arrays["convective_coeff"] = arrays["convective_coeff"] * wind_factor
    return arrays


def run_simulation(config: SimulationConfig | None = None,
                   grid: np.ndarray | None = None,
                   params: dict[str, SurfaceParams] | None = None,
                   scenario: str = "baseline") -> SimulationResult:
    """Run spin-up + one analysis day and return the full result."""
    config = config or SimulationConfig()
    if grid is None:
        from .city import generate_city
        grid = generate_city(config.grid_size, config.seed)
    params = params or default_params()
    missing = [n for n in CLASS_NAMES if n not in params]
    if missing:
        raise ValueError(f"params missing classes: {missing}")

    forcing = forcing_series(config)
    hours = forcing["hours"]
    steps = len(hours)
    p = _param_arrays(grid, params, config.wind_factor)
    rural = RURAL_REFERENCE

    ts = np.full(grid.shape, config.air_temp_mean_c + CELSIUS_TO_KELVIN, dtype=float)
    ts_rural = config.air_temp_mean_c + CELSIUS_TO_KELVIN

    city_mean = np.empty(steps)
    rural_series = np.empty(steps)
    class_series = {name: np.full(steps, np.nan) for name in CLASS_NAMES}
    snapshots: dict[float, np.ndarray] = {}
    snapshot_steps = {int(round(h * 3600.0 / config.dt_seconds)) % steps: h
                      for h in SNAPSHOT_HOURS}
    max_residual = 0.0
    peak_flux_means: dict[str, float] = {}
    peak_step = int(np.argmax(forcing["solar_wm2"]))

    total_days = config.spinup_days + 1
    for day in range(total_days):
        analysis = day == total_days - 1
        for i in range(steps):
            solar = float(forcing["solar_wm2"][i])
            ldown = float(forcing["longwave_down_wm2"][i])
            t_air_k = float(forcing["air_temp_c"][i]) + CELSIUS_TO_KELVIN
            activity = float(forcing["anthropogenic_factor"][i])

            if analysis:
                # Record state at the start of the step, then advance.
                ts_c = ts - CELSIUS_TO_KELVIN
                city_mean[i] = float(np.mean(ts_c))
                rural_series[i] = ts_rural - CELSIUS_TO_KELVIN
                for idx, name in enumerate(CLASS_NAMES):
                    mask = grid == idx
                    if np.any(mask):
                        class_series[name][i] = float(np.mean(ts_c[mask]))
                if i in snapshot_steps:
                    snapshots[snapshot_steps[i]] = ts_c.copy()

            ts, fluxes = step_temperature(
                ts, albedo=p["albedo"], emissivity=p["emissivity"],
                et_fraction=p["et_fraction"], heat_capacity=p["heat_capacity"],
                convective_coeff=p["convective_coeff"],
                anthropogenic_wm2=p["anthropogenic_peak"] * activity,
                solar_wm2=solar, longwave_down_wm2=ldown, t_air_k=t_air_k,
                dt_seconds=config.dt_seconds,
            )
            ts_rural_arr, _ = step_temperature(
                ts_rural, albedo=rural.albedo, emissivity=rural.emissivity,
                et_fraction=rural.et_fraction, heat_capacity=rural.heat_capacity,
                convective_coeff=rural.convective_coeff * config.wind_factor,
                anthropogenic_wm2=0.0, solar_wm2=solar,
                longwave_down_wm2=ldown, t_air_k=t_air_k,
                dt_seconds=config.dt_seconds,
            )
            ts_rural = float(ts_rural_arr)

            if analysis:
                max_residual = max(max_residual, closure_residual(fluxes))
                if i == peak_step:
                    peak_flux_means = {
                        k: float(np.mean(v)) for k, v in fluxes.items()
                    }

    return SimulationResult(
        scenario=scenario, config=config, grid=grid, hours=hours,
        city_mean_c=city_mean, rural_c=rural_series,
        air_temp_c=forcing["air_temp_c"], class_mean_c=class_series,
        snapshots_c=snapshots, max_closure_residual_wm2=max_residual,
        peak_flux_means_wm2=peak_flux_means,
    )
