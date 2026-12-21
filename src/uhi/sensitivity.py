"""One-at-a-time sensitivity sweeps around the baseline."""
from __future__ import annotations

from dataclasses import replace

import numpy as np

from .city import generate_city
from .config import SimulationConfig
from .landcover import default_params
from .simulation import run_simulation

# parameter -> (values to try, human label)
SWEEPS: dict[str, tuple[list[float], str]] = {
    "albedo_delta": ([-0.10, -0.05, 0.0, 0.05, 0.10, 0.20],
                     "uniform albedo change, all classes"),
    "et_delta": ([-0.10, 0.0, 0.10, 0.20, 0.30],
                 "uniform evapotranspiration-fraction change, all classes"),
    "heat_capacity_scale": ([0.5, 1.0, 2.0, 4.0],
                            "thermal-inertia (heat capacity) multiplier"),
    "solar_peak_wm2": ([600.0, 750.0, 850.0, 1000.0],
                       "peak solar irradiance, W m-2"),
    "air_temp_mean_c": ([24.0, 28.0, 32.0],
                        "mean air temperature, deg C"),
    "wind_factor": ([0.5, 1.0, 2.0],
                    "convective-transfer (wind) multiplier"),
}


def _run_one(config: SimulationConfig, grid, parameter: str, value: float) -> dict:
    params = default_params()
    cfg = config
    if parameter == "albedo_delta":
        params = {n: p.with_changes(albedo=p.albedo + value) for n, p in params.items()}
    elif parameter == "et_delta":
        params = {n: p.with_changes(et_fraction=p.et_fraction + value)
                  for n, p in params.items()}
    elif parameter == "heat_capacity_scale":
        params = {n: p.with_changes(heat_capacity=p.heat_capacity * value)
                  for n, p in params.items()}
    elif parameter == "solar_peak_wm2":
        cfg = replace(config, solar_peak_wm2=value)
    elif parameter == "air_temp_mean_c":
        cfg = replace(config, air_temp_mean_c=value)
    elif parameter == "wind_factor":
        cfg = replace(config, wind_factor=value)
    else:
        raise ValueError(f"unknown sensitivity parameter: {parameter!r}")
    result = run_simulation(cfg, grid, params, scenario=f"{parameter}={value}")
    s = result.summary()
    return {"parameter": parameter, "value": value,
            "city_mean_c": s["mean_c"], "city_peak_c": s["max_c"],
            "uhi_max_c": s["uhi_max_c"]}


def sensitivity_sweep(config: SimulationConfig | None = None,
                      parameters: list[str] | None = None) -> list[dict]:
    """Run every (or the selected) sweep; rows include a per-parameter slope
    of city peak temperature vs parameter value (least squares)."""
    config = config or SimulationConfig()
    # A smaller grid keeps the sweep fast; class mix is preserved by design.
    sweep_config = replace(config, grid_size=min(config.grid_size, 32))
    grid = generate_city(sweep_config.grid_size, sweep_config.seed)
    rows: list[dict] = []
    for parameter in (parameters or list(SWEEPS)):
        values, _label = SWEEPS[parameter]
        param_rows = [_run_one(sweep_config, grid, parameter, v) for v in values]
        xs = np.array([r["value"] for r in param_rows], dtype=float)
        ys = np.array([r["city_peak_c"] for r in param_rows], dtype=float)
        slope = float(np.polyfit(xs, ys, 1)[0]) if len(xs) > 1 else 0.0
        for r in param_rows:
            r["peak_slope_per_unit"] = slope
        rows.extend(param_rows)
    return rows
