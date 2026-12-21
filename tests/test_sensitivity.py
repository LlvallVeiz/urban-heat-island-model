from uhi.sensitivity import SWEEPS, sensitivity_sweep


def test_sweep_catalogue():
    assert set(SWEEPS) == {"albedo_delta", "et_delta", "heat_capacity_scale",
                           "solar_peak_wm2", "air_temp_mean_c", "wind_factor"}


def test_albedo_sweep_monotone_and_negative_slope(small_config):
    rows = sensitivity_sweep(small_config, parameters=["albedo_delta"])
    peaks = [r["city_peak_c"] for r in rows]
    assert peaks == sorted(peaks, reverse=True)
    assert rows[0]["peak_slope_per_unit"] < 0


def test_solar_sweep_positive_slope(small_config):
    rows = sensitivity_sweep(small_config, parameters=["solar_peak_wm2"])
    assert rows[0]["peak_slope_per_unit"] > 0
    assert rows[-1]["city_peak_c"] > rows[0]["city_peak_c"]
