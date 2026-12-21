"""Urban heat island model: synthetic city, surface energy balance,
diurnal cycle, UHI intensity and mitigation scenarios."""

from .city import class_fractions, describe_city, generate_city, uniform_city
from .config import SimulationConfig
from .landcover import CLASS_NAMES, LAND_COVER, RURAL_REFERENCE, SurfaceParams
from .scenarios import SCENARIO_NAMES, apply_scenario, run_scenarios
from .sensitivity import sensitivity_sweep
from .simulation import SimulationResult, run_simulation
from .validation import run_validation

__version__ = "1.0.0"

__all__ = [
    "CLASS_NAMES", "LAND_COVER", "RURAL_REFERENCE", "SCENARIO_NAMES",
    "SimulationConfig", "SimulationResult", "SurfaceParams",
    "apply_scenario", "class_fractions", "describe_city", "generate_city",
    "run_scenarios", "run_simulation", "run_validation",
    "sensitivity_sweep", "uniform_city",
]
