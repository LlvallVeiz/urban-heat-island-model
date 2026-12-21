import numpy as np
import pytest

from uhi.city import uniform_city
from uhi.landcover import default_params
from uhi.simulation import SNAPSHOT_HOURS, run_simulation


def test_baseline_shapes_and_snapshots(baseline, small_config):
    assert len(baseline.hours) == small_config.steps_per_day
    assert baseline.city_mean_c.shape == baseline.hours.shape
    assert set(baseline.snapshots_c) == set(SNAPSHOT_HOURS)
    for grid in baseline.snapshots_c.values():
        assert grid.shape == baseline.grid.shape


def test_baseline_city_warmer_than_rural(baseline):
    s = baseline.summary()
    assert s["uhi_mean_c"] > 0
    assert s["uhi_max_c"] > s["uhi_mean_c"]
    assert s["mean_c"] > s["rural_mean_c"]


def test_diurnal_cycle_peaks_in_afternoon(baseline):
    s = baseline.summary()
    assert 12.0 <= s["peak_hour"] <= 19.0
    assert s["max_c"] > s["min_c"] + 5  # clear diurnal swing


def test_closure_residual_tiny(baseline):
    assert baseline.max_closure_residual_wm2 < 1e-6
    assert baseline.peak_flux_means_wm2["net_radiation"] > 0


def test_road_hottest_water_coolest_by_day(baseline):
    s = baseline.summary()
    assert s["class_peak_c"]["road"] > s["class_peak_c"]["park"]
    assert s["class_peak_c"]["water"] < s["class_peak_c"]["residential"]


def test_uniform_park_city_cooler_than_uniform_road(small_config):
    park = run_simulation(small_config, uniform_city("park", 16))
    road = run_simulation(small_config, uniform_city("road", 16))
    assert park.summary()["max_c"] < road.summary()["max_c"] - 3


def test_missing_params_rejected(small_config, small_grid):
    params = default_params()
    del params["road"]
    with pytest.raises(ValueError):
        run_simulation(small_config, small_grid, params)


def test_uhi_series_is_city_minus_rural(baseline):
    assert np.allclose(baseline.uhi_c, baseline.city_mean_c - baseline.rural_c)
