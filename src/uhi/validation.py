"""Self-validation: energy-balance closure and known limiting cases.

Each check returns ``(name, passed, detail)``. These are physics sanity
checks with known expected behaviour, not fits to observations.
"""
from __future__ import annotations

from dataclasses import replace

import numpy as np

from .atmosphere import solar_irradiance
from .city import generate_city, uniform_city
from .config import SimulationConfig
from .constants import CELSIUS_TO_KELVIN
from .energy import closure_residual, net_radiation, step_temperature
from .landcover import RURAL_REFERENCE, default_params
from .simulation import run_simulation

_SMALL = SimulationConfig(grid_size=16, seed=7)


def _check(name, passed, detail):
    return {"name": name, "passed": bool(passed), "detail": detail}


def run_validation(config: SimulationConfig | None = None) -> list[dict]:
    config = config or _SMALL
    checks: list[dict] = []

    # 1. Perfect reflector absorbs no shortwave: Rn(albedo=1) has no solar term.
    ts_k = 300.0
    rn_full_sun = float(net_radiation(ts_k, 1.0, 0.95, 900.0, 400.0))
    rn_no_sun = float(net_radiation(ts_k, 1.0, 0.95, 0.0, 400.0))
    checks.append(_check(
        "albedo=1 absorbs no solar radiation",
        abs(rn_full_sun - rn_no_sun) < 1e-9,
        f"Rn(solar=900)={rn_full_sun:.3f}, Rn(solar=0)={rn_no_sun:.3f} W/m2"))

    # 2. Night solar irradiance is exactly zero.
    night = [solar_irradiance(h, config) for h in (0.0, 3.0, 23.0)]
    checks.append(_check(
        "solar irradiance is zero at night",
        all(v == 0.0 for v in night), f"night values={night}"))

    # 3. One-step energy-balance closure on a random field.
    rng = np.random.default_rng(0)
    shape = (10, 10)
    _, fluxes = step_temperature(
        300.0 + rng.normal(0, 5, shape), albedo=rng.uniform(0, 0.6, shape),
        emissivity=0.95, et_fraction=rng.uniform(0, 0.8, shape),
        heat_capacity=800_000.0, convective_coeff=15.0,
        anthropogenic_wm2=20.0, solar_wm2=800.0, longwave_down_wm2=420.0,
        t_air_k=301.0, dt_seconds=120.0)
    residual = closure_residual(fluxes)
    checks.append(_check(
        "single-step energy balance closes",
        residual < 1e-6, f"max residual={residual:.2e} W/m2"))

    # 4. Full-day closure + finite temperatures.
    grid = generate_city(config.grid_size, config.seed)
    baseline = run_simulation(config, grid, scenario="baseline")
    checks.append(_check(
        "full-day energy balance closes",
        baseline.max_closure_residual_wm2 < 1e-6,
        f"max residual={baseline.max_closure_residual_wm2:.2e} W/m2"))
    checks.append(_check(
        "temperatures finite and physically bounded",
        bool(np.all(np.isfinite(baseline.city_mean_c)))
        and baseline.city_mean_c.min() > -20 and baseline.city_mean_c.max() < 90,
        f"city mean range {baseline.city_mean_c.min():.1f}.."
        f"{baseline.city_mean_c.max():.1f} C"))

    # 5. Uniform rural-parameter city => UHI ~ 0 (identical physics).
    params = default_params()
    params = {name: replace(RURAL_REFERENCE, name=name) for name in params}
    rural_city = run_simulation(config, uniform_city("park", config.grid_size),
                                params, scenario="rural-uniform")
    max_abs_uhi = float(np.max(np.abs(rural_city.uhi_c)))
    checks.append(_check(
        "uniform rural city has zero UHI",
        max_abs_uhi < 1e-6, f"max |UHI|={max_abs_uhi:.2e} C"))

    # 6. Higher albedo => cooler daytime peak (monotone response).
    peaks = []
    for delta in (-0.1, 0.0, 0.2):
        p = {n: q.with_changes(albedo=q.albedo + delta)
             for n, q in default_params().items()}
        peaks.append(run_simulation(config, grid, p).summary()["max_c"])
    checks.append(_check(
        "higher albedo lowers peak temperature",
        peaks[0] > peaks[1] > peaks[2],
        f"peak at albedo delta -0.1/0/+0.2 = "
        f"{peaks[0]:.2f}/{peaks[1]:.2f}/{peaks[2]:.2f} C"))

    # 7. Higher evapotranspiration => cooler daytime peak.
    peaks_et = []
    for delta in (0.0, 0.3):
        p = {n: q.with_changes(et_fraction=q.et_fraction + delta)
             for n, q in default_params().items()}
        peaks_et.append(run_simulation(config, grid, p).summary()["max_c"])
    checks.append(_check(
        "higher evapotranspiration lowers peak temperature",
        peaks_et[1] < peaks_et[0],
        f"peak ET delta 0/+0.3 = {peaks_et[0]:.2f}/{peaks_et[1]:.2f} C"))

    # 8. Water's thermal inertia damps its diurnal swing vs roads.
    amp = {}
    for cls in ("water", "road"):
        series = baseline.class_mean_c[cls]
        amp[cls] = float(np.nanmax(series) - np.nanmin(series))
    checks.append(_check(
        "water diurnal amplitude < road amplitude",
        amp["water"] < amp["road"],
        f"water={amp['water']:.2f} C, road={amp['road']:.2f} C"))

    # 9. Baseline city is warmer than rural at peak UHI (sign check).
    checks.append(_check(
        "baseline peak UHI is positive",
        baseline.summary()["uhi_max_c"] > 0,
        f"peak UHI={baseline.summary()['uhi_max_c']:.2f} C"))

    # 10. Spin-up independence: extra spin-up day barely changes the answer.
    longer = run_simulation(replace(config, spinup_days=config.spinup_days + 2),
                            grid, scenario="baseline-long-spinup")
    drift = abs(longer.summary()["mean_c"] - baseline.summary()["mean_c"])
    checks.append(_check(
        "result is spin-up independent",
        drift < 0.05, f"mean-T drift with +2 spin-up days={drift:.4f} C"))

    return checks


def validation_report(config: SimulationConfig | None = None) -> str:
    checks = run_validation(config)
    lines = ["Validation checks:"]
    for c in checks:
        mark = "PASS" if c["passed"] else "FAIL"
        lines.append(f"  [{mark}] {c['name']} — {c['detail']}")
    n_pass = sum(c["passed"] for c in checks)
    lines.append(f"{n_pass}/{len(checks)} checks passed.")
    return "\n".join(lines)
