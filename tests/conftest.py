import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from uhi.city import generate_city  # noqa: E402
from uhi.config import SimulationConfig  # noqa: E402
from uhi.simulation import run_simulation  # noqa: E402


@pytest.fixture(scope="session")
def small_config():
    return SimulationConfig(grid_size=16, seed=7, spinup_days=1)


@pytest.fixture(scope="session")
def small_grid(small_config):
    return generate_city(small_config.grid_size, small_config.seed)


@pytest.fixture(scope="session")
def baseline(small_config, small_grid):
    return run_simulation(small_config, small_grid, scenario="baseline")
