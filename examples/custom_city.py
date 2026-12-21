#!/usr/bin/env python3.12
"""Build a hand-made city from labels and simulate it (e.g. a park-heavy plan)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from uhi import SimulationConfig, run_simulation  # noqa: E402
from uhi.city import city_from_labels  # noqa: E402

labels = [
    ["water", "park", "park", "residential", "residential", "road", "commercial", "commercial"],
    ["water", "park", "residential", "residential", "road", "commercial", "commercial", "industrial"],
    ["water", "park", "residential", "road", "road", "commercial", "industrial", "industrial"],
    ["water", "park", "park", "residential", "road", "residential", "industrial", "industrial"],
] * 4
grid = city_from_labels(labels)
result = run_simulation(SimulationConfig(grid_size=8), grid)
s = result.summary()
print(f"Custom {grid.shape[0]}x{grid.shape[1]} city: mean {s['mean_c']:.2f} C, "
      f"peak {s['max_c']:.2f} C, peak UHI {s['uhi_max_c']:.2f} C")
