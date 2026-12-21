"""Deterministic synthetic-city generation.

The city is intentionally synthetic: a radial commercial core, an industrial
sector, residential fabric, a road grid, park blobs and a river. It exists so
the physics and the mitigation logic can be exercised end to end and tested
reproducibly; it is not a map of any real place.
"""
from __future__ import annotations

import numpy as np

from .landcover import CLASS_NAMES

_NAME_TO_INDEX = {name: i for i, name in enumerate(CLASS_NAMES)}


def generate_city(size: int = 48, seed: int = 42) -> np.ndarray:
    """Return an ``(size, size)`` int array of land-cover class indices."""
    if size < 8:
        raise ValueError("synthetic city needs size >= 8 to contain every class")
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:size, 0:size]
    cx = cy = (size - 1) / 2.0
    dist = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / (size / 2.0)  # 0 centre, ~1.41 corners
    angle = np.arctan2(yy - cy, xx - cx)
    noise = rng.normal(0.0, 0.06, size=(size, size))

    grid = np.full((size, size), _NAME_TO_INDEX["residential"], dtype=int)

    # Industrial sector: a wedge on the south-east side of the ring.
    industrial = (dist + noise > 0.42) & (dist + noise < 0.95) & (angle > 0.15) & (angle < 1.25)
    grid[industrial] = _NAME_TO_INDEX["industrial"]

    # Commercial core.
    grid[dist + noise < 0.30] = _NAME_TO_INDEX["commercial"]

    # Park blobs at seeded locations away from the very centre.
    n_parks = max(3, size // 10)
    for _ in range(n_parks):
        px, py = rng.uniform(0.12, 0.88, size=2) * (size - 1)
        radius = rng.uniform(0.06, 0.11) * size
        blob = (xx - px) ** 2 + (yy - py) ** 2 <= radius ** 2
        grid[blob] = _NAME_TO_INDEX["park"]

    # Road grid every 8 cells (offset so roads cross the core).
    road_lines = (xx % 8 == 3) | (yy % 8 == 3)
    grid[road_lines] = _NAME_TO_INDEX["road"]

    # River: a meandering band, drawn last so it cuts through everything.
    river_centre = 0.22 * size + 0.08 * size * np.sin(yy / size * 2.4)
    river = np.abs(xx - river_centre) <= max(1.0, size * 0.022)
    grid[river] = _NAME_TO_INDEX["water"]

    return grid


def uniform_city(class_name: str, size: int = 8) -> np.ndarray:
    """A city made of a single class (used for limiting-case validation)."""
    if class_name not in _NAME_TO_INDEX:
        raise KeyError(f"unknown land-cover class: {class_name!r}")
    return np.full((size, size), _NAME_TO_INDEX[class_name], dtype=int)


def city_from_labels(labels: list[list[str]]) -> np.ndarray:
    """Build a grid from rows of class names (hand-made test cities)."""
    rows = []
    width = None
    for row in labels:
        if width is None:
            width = len(row)
        elif len(row) != width:
            raise ValueError("all rows must have the same length")
        rows.append([_NAME_TO_INDEX[name] for name in row])  # KeyError if unknown
    if not rows or width == 0:
        raise ValueError("labels must be a non-empty grid")
    return np.array(rows, dtype=int)


def class_fractions(grid: np.ndarray) -> dict[str, float]:
    """Fraction of cells in each class (all classes present as keys)."""
    total = grid.size
    return {
        name: float(np.count_nonzero(grid == i)) / total
        for i, name in enumerate(CLASS_NAMES)
    }


def describe_city(grid: np.ndarray) -> str:
    fractions = class_fractions(grid)
    lines = [f"Synthetic city {grid.shape[0]}x{grid.shape[1]} ({grid.size} cells):"]
    for name in CLASS_NAMES:
        lines.append(f"  {name:<12s} {fractions[name] * 100:5.1f}%")
    return "\n".join(lines)
