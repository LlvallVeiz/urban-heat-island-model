"""Diurnal atmospheric forcing: sun, air temperature, longwave, activity."""
from __future__ import annotations

import math

import numpy as np

from .config import SimulationConfig
from .constants import CELSIUS_TO_KELVIN, SIGMA


def solar_irradiance(hour: float, config: SimulationConfig) -> float:
    """Downwelling shortwave radiation, W m-2, at local solar ``hour``.

    A smooth daylight curve peaking at solar noon. Exactly zero at night,
    which the validation suite relies on as a limiting case.
    """
    h = hour % 24.0
    if h <= config.sunrise_hour or h >= config.sunset_hour:
        return 0.0
    phase = math.pi * (h - config.sunrise_hour) / (config.sunset_hour - config.sunrise_hour)
    return config.solar_peak_wm2 * (math.sin(phase) ** 1.2)


def air_temperature_c(hour: float, config: SimulationConfig) -> float:
    """Reference (rural, well-mixed) air temperature, degrees C."""
    phase = 2.0 * math.pi * (hour - config.air_temp_peak_hour) / 24.0
    return config.air_temp_mean_c + config.air_temp_amplitude_c * math.cos(phase)


def longwave_down_wm2(hour: float, config: SimulationConfig) -> float:
    """Downwelling longwave radiation from a grey atmosphere, W m-2."""
    t_air_k = air_temperature_c(hour, config) + CELSIUS_TO_KELVIN
    return config.atmospheric_emissivity * SIGMA * t_air_k ** 4


def anthropogenic_factor(hour: float) -> float:
    """Diurnal activity profile in [0.25, 1]: quiet at night, busy by day."""
    h = hour % 24.0
    day = 0.5 + 0.5 * math.cos(2.0 * math.pi * (h - 14.0) / 24.0)
    return 0.25 + 0.75 * day


def forcing_series(config: SimulationConfig) -> dict[str, np.ndarray]:
    """One day of forcing sampled every ``dt_seconds`` (analysis-day grid)."""
    steps = config.steps_per_day
    hours = np.arange(steps) * config.dt_seconds / 3600.0
    return {
        "hours": hours,
        "solar_wm2": np.array([solar_irradiance(h, config) for h in hours]),
        "air_temp_c": np.array([air_temperature_c(h, config) for h in hours]),
        "longwave_down_wm2": np.array([longwave_down_wm2(h, config) for h in hours]),
        "anthropogenic_factor": np.array([anthropogenic_factor(h) for h in hours]),
    }
