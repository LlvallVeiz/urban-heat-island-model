"""Mitigation scenarios: parameter transforms + comparison vs baseline.

Energy/CO2 figures are *model estimates* built from the transparent
coefficients in :mod:`uhi.constants`; they are labelled as such everywhere
they are reported and must not be quoted as measurements.
"""
from __future__ import annotations

from dataclasses import dataclass, replace

import numpy as np

from .config import SimulationConfig
from .constants import (COMFORT_THRESHOLD_C, COOLING_KWH_PER_M2_PER_DEGREE_HOUR,
                        GRID_CO2_KG_PER_KWH)
from .landcover import SurfaceParams, default_params
from .metrics import degree_hours
from .simulation import SimulationResult, run_simulation

BUILT_CLASSES = ("residential", "commercial", "industrial")


@dataclass(frozen=True)
class Scenario:
    name: str
    title: str
    description: str


SCENARIOS: list[Scenario] = [
    Scenario("baseline", "Baseline", "No mitigation; default surface parameters."),
    Scenario("cool_roofs", "Cool roofs",
             "High-albedo roof coatings on built classes (+0.15 effective cell albedo at full coverage; roofs are only part of a cell)."),
    Scenario("urban_trees", "Urban trees",
             "Street/park tree canopy: evapotranspiration up, slight albedo up, "
             "more thermal inertia on built classes and roads."),
    Scenario("green_roofs", "Green roofs",
             "Vegetated roofs on built classes: evapotranspiration and thermal "
             "inertia up, albedo slightly up."),
    Scenario("pavement_albedo", "High-albedo pavement",
             "Reflective pavement: road albedo +0.20 at full coverage."),
    Scenario("combined", "Combined package",
             "Cool roofs + urban trees + green roofs + high-albedo pavement together."),
]

SCENARIO_NAMES = [s.name for s in SCENARIOS]


def apply_scenario(params: dict[str, SurfaceParams], name: str,
                   coverage: float = 0.8) -> dict[str, SurfaceParams]:
    """Return a transformed copy of ``params`` for scenario ``name``.

    ``coverage`` (0..1) is the fraction of eligible surfaces actually treated;
    parameter deltas scale linearly with it.
    """
    if not 0.0 <= coverage <= 1.0:
        raise ValueError("coverage must be in [0, 1]")
    if name not in SCENARIO_NAMES:
        raise ValueError(f"unknown scenario {name!r}; known: {SCENARIO_NAMES}")
    out = dict(params)
    if name == "baseline" or coverage == 0.0:
        return out

    def bump(classes, **deltas):
        for cls in classes:
            p = out[cls]
            changes = {}
            for field_name, delta in deltas.items():
                if field_name == "heat_capacity_factor":
                    changes["heat_capacity"] = p.heat_capacity * (1.0 + delta * coverage)
                else:
                    changes[field_name] = getattr(p, field_name) + delta * coverage
            out[cls] = p.with_changes(**changes)

    if name in ("cool_roofs", "combined"):
        bump(BUILT_CLASSES, albedo=+0.15)
    if name in ("urban_trees", "combined"):
        bump(BUILT_CLASSES + ("road",), et_fraction=+0.15, albedo=+0.02,
             heat_capacity_factor=+0.25)
    if name in ("green_roofs", "combined"):
        bump(BUILT_CLASSES, et_fraction=+0.15, albedo=+0.03,
             heat_capacity_factor=+0.40)
    if name in ("pavement_albedo", "combined"):
        bump(("road",), albedo=+0.20)
    return out


def compare_to_baseline(baseline: SimulationResult,
                        result: SimulationResult) -> dict:
    """Delta-T and labelled energy/CO2 *estimates* for one scenario."""
    base, res = baseline.summary(), result.summary()
    dh_base = degree_hours(baseline.hours, baseline.city_mean_c, COMFORT_THRESHOLD_C)
    dh_res = degree_hours(result.hours, result.city_mean_c, COMFORT_THRESHOLD_C)
    dh_saved = dh_base - dh_res
    kwh_saved = dh_saved * COOLING_KWH_PER_M2_PER_DEGREE_HOUR
    return {
        "scenario": result.scenario,
        "city_mean_c": res["mean_c"],
        "city_peak_c": res["max_c"],
        "uhi_mean_c": res["uhi_mean_c"],
        "uhi_max_c": res["uhi_max_c"],
        "delta_mean_c": res["mean_c"] - base["mean_c"],
        "delta_peak_c": res["max_c"] - base["max_c"],
        "delta_uhi_max_c": res["uhi_max_c"] - base["uhi_max_c"],
        "degree_hours_above_26c": dh_res,
        "degree_hours_saved": dh_saved,
        # Model estimates only — see module docstring.
        "est_cooling_kwh_saved_per_m2_day": kwh_saved,
        "est_co2_kg_saved_per_m2_day": kwh_saved * GRID_CO2_KG_PER_KWH,
    }


def run_scenarios(config: SimulationConfig | None = None,
                  grid: np.ndarray | None = None,
                  coverage: float = 0.8,
                  names: list[str] | None = None,
                  ) -> tuple[dict[str, SimulationResult], list[dict]]:
    """Run baseline + mitigation scenarios; return results and comparison rows."""
    config = config or SimulationConfig()
    if grid is None:
        from .city import generate_city
        grid = generate_city(config.grid_size, config.seed)
    base_params = default_params()
    results: dict[str, SimulationResult] = {}
    for name in (names or SCENARIO_NAMES):
        params = apply_scenario(base_params, name, coverage)
        results[name] = run_simulation(config, grid, params, scenario=name)
    if "baseline" not in results:
        results["baseline"] = run_simulation(config, grid, base_params, scenario="baseline")
    rows = [compare_to_baseline(results["baseline"], results[name])
            for name in (names or SCENARIO_NAMES)]
    return results, rows
