import json

import pytest

from uhi.config import SimulationConfig


def test_defaults_valid_and_steps():
    cfg = SimulationConfig()
    assert cfg.steps_per_day == 720
    assert cfg.grid_size == 48


@pytest.mark.parametrize("kwargs", [
    {"grid_size": 2}, {"dt_seconds": 5}, {"dt_seconds": 5000},
    {"spinup_days": -1}, {"solar_peak_wm2": -1},
    {"sunrise_hour": 19, "sunset_hour": 6},
    {"atmospheric_emissivity": 0}, {"wind_factor": 0},
])
def test_invalid_config_rejected(kwargs):
    with pytest.raises(ValueError):
        SimulationConfig(**kwargs)


def test_dict_roundtrip_and_unknown_key():
    cfg = SimulationConfig(grid_size=24, seed=9)
    assert SimulationConfig.from_dict(cfg.to_dict()) == cfg
    with pytest.raises(ValueError):
        SimulationConfig.from_dict({"nonsense": 1})


def test_json_file(tmp_path):
    path = tmp_path / "cfg.json"
    path.write_text(json.dumps({"grid_size": 20, "air_temp_mean_c": 30.0}))
    cfg = SimulationConfig.from_json_file(path)
    assert cfg.grid_size == 20 and cfg.air_temp_mean_c == 30.0
