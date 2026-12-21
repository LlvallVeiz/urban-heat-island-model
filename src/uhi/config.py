"""Simulation configuration."""
from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass(frozen=True)
class SimulationConfig:
    """All knobs for one simulation run.

    The model integrates ``spinup_days`` of repeated diurnal forcing before
    the analysis day so the result does not depend on the arbitrary initial
    surface temperature.
    """

    grid_size: int = 48
    seed: int = 42
    dt_seconds: float = 120.0
    spinup_days: int = 3
    solar_peak_wm2: float = 850.0
    sunrise_hour: float = 6.0
    sunset_hour: float = 18.5
    air_temp_mean_c: float = 28.0
    air_temp_amplitude_c: float = 5.0
    air_temp_peak_hour: float = 15.0
    atmospheric_emissivity: float = 0.82
    wind_factor: float = 1.0  # scales every convective coefficient

    def __post_init__(self) -> None:
        if self.grid_size < 4:
            raise ValueError("grid_size must be at least 4")
        if not 10.0 <= self.dt_seconds <= 900.0:
            raise ValueError("dt_seconds must be in [10, 900] for explicit-Euler stability")
        if self.spinup_days < 0:
            raise ValueError("spinup_days must be >= 0")
        if self.solar_peak_wm2 < 0:
            raise ValueError("solar_peak_wm2 must be >= 0")
        if not 0.0 <= self.sunrise_hour < self.sunset_hour <= 24.0:
            raise ValueError("require 0 <= sunrise_hour < sunset_hour <= 24")
        if self.air_temp_amplitude_c < 0:
            raise ValueError("air_temp_amplitude_c must be >= 0")
        if not 0.0 < self.atmospheric_emissivity <= 1.0:
            raise ValueError("atmospheric_emissivity must be in (0, 1]")
        if self.wind_factor <= 0:
            raise ValueError("wind_factor must be positive")

    @property
    def steps_per_day(self) -> int:
        return int(round(86400.0 / self.dt_seconds))

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "SimulationConfig":
        known = {f for f in cls.__dataclass_fields__}  # type: ignore[attr-defined]
        unknown = set(data) - known
        if unknown:
            raise ValueError(f"unknown config keys: {sorted(unknown)}")
        return cls(**data)

    @classmethod
    def from_json_file(cls, path: str | Path) -> "SimulationConfig":
        return cls.from_dict(json.loads(Path(path).read_text(encoding="utf-8")))
