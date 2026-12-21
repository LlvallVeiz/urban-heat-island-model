import pytest

from uhi.atmosphere import (air_temperature_c, anthropogenic_factor,
                            forcing_series, longwave_down_wm2,
                            solar_irradiance)
from uhi.config import SimulationConfig

CFG = SimulationConfig()


def test_solar_zero_at_night_positive_at_noon():
    assert solar_irradiance(0, CFG) == 0.0
    assert solar_irradiance(23, CFG) == 0.0
    assert solar_irradiance(12.25, CFG) == pytest.approx(CFG.solar_peak_wm2, rel=0.01)


def test_solar_wraps_past_midnight():
    assert solar_irradiance(24 + 12.25, CFG) == pytest.approx(
        solar_irradiance(12.25, CFG))


def test_air_temperature_peak_and_trough():
    assert air_temperature_c(CFG.air_temp_peak_hour, CFG) == pytest.approx(
        CFG.air_temp_mean_c + CFG.air_temp_amplitude_c)
    assert air_temperature_c(CFG.air_temp_peak_hour + 12, CFG) == pytest.approx(
        CFG.air_temp_mean_c - CFG.air_temp_amplitude_c)


def test_longwave_positive_and_rises_with_temperature():
    warm = SimulationConfig(air_temp_mean_c=35)
    cold = SimulationConfig(air_temp_mean_c=10)
    assert 0 < longwave_down_wm2(12, cold) < longwave_down_wm2(12, warm)


def test_anthropogenic_factor_bounds():
    values = [anthropogenic_factor(h / 2) for h in range(48)]
    assert min(values) >= 0.25
    assert max(values) <= 1.0
    assert anthropogenic_factor(14) > anthropogenic_factor(3)


def test_forcing_series_shapes():
    series = forcing_series(CFG)
    assert len(series["hours"]) == CFG.steps_per_day
    assert series["hours"][0] == 0
    assert series["solar_wm2"].max() == pytest.approx(CFG.solar_peak_wm2, rel=0.02)
