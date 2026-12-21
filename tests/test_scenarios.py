import pytest

from uhi.landcover import default_params
from uhi.scenarios import SCENARIO_NAMES, apply_scenario, run_scenarios


def test_scenario_catalogue():
    assert SCENARIO_NAMES == ["baseline", "cool_roofs", "urban_trees",
                              "green_roofs", "pavement_albedo", "combined"]


def test_cool_roofs_raise_built_albedo_only():
    base = default_params()
    out = apply_scenario(base, "cool_roofs", coverage=1.0)
    assert out["residential"].albedo > base["residential"].albedo
    assert out["park"].albedo == base["park"].albedo
    assert out["water"].albedo == base["water"].albedo


def test_zero_coverage_is_baseline():
    base = default_params()
    out = apply_scenario(base, "combined", coverage=0.0)
    assert out == base


def test_coverage_scales_deltas():
    base = default_params()
    half = apply_scenario(base, "pavement_albedo", coverage=0.5)
    full = apply_scenario(base, "pavement_albedo", coverage=1.0)
    assert base["road"].albedo < half["road"].albedo < full["road"].albedo


def test_invalid_scenario_and_coverage():
    with pytest.raises(ValueError):
        apply_scenario(default_params(), "magic_dome")
    with pytest.raises(ValueError):
        apply_scenario(default_params(), "cool_roofs", coverage=1.5)


@pytest.fixture(scope="module")
def scenario_run(small_config, small_grid):
    return run_scenarios(small_config, small_grid, coverage=0.8)


def test_every_mitigation_cools(scenario_run):
    _, rows = scenario_run
    for row in rows:
        if row["scenario"] == "baseline":
            assert row["delta_peak_c"] == pytest.approx(0.0)
        else:
            assert row["delta_peak_c"] < 0
            assert row["delta_mean_c"] < 0
            assert row["est_cooling_kwh_saved_per_m2_day"] > 0
            assert row["est_co2_kg_saved_per_m2_day"] > 0


def test_combined_cools_most(scenario_run):
    _, rows = scenario_run
    by_name = {r["scenario"]: r for r in rows}
    combined = by_name["combined"]["delta_peak_c"]
    for name, row in by_name.items():
        if name not in ("baseline", "combined"):
            assert combined < row["delta_peak_c"]
