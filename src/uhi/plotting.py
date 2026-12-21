"""Matplotlib figures: temperature heatmaps and diurnal curves."""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from .simulation import SimulationResult  # noqa: E402


def preview_figure(baseline: SimulationResult, mitigated: SimulationResult,
                   hour: float = 15.0):
    """Baseline vs mitigation heatmaps at ``hour`` + diurnal curves.

    Both heatmaps share one colour scale so the mitigation cooling is
    visually honest.
    """
    base_grid = baseline.snapshots_c[hour]
    mit_grid = mitigated.snapshots_c[hour]
    vmin = float(min(np.min(base_grid), np.min(mit_grid)))
    vmax = float(max(np.max(base_grid), np.max(mit_grid)))

    fig, axes = plt.subplots(1, 3, figsize=(15, 4.8),
                             gridspec_kw={"width_ratios": [1, 1, 1.25]})
    for ax, grid, title in (
        (axes[0], base_grid, f"Baseline surface T, {hour:.0f}:00"),
        (axes[1], mit_grid, f"Combined mitigation, {hour:.0f}:00"),
    ):
        im = ax.imshow(grid, cmap="inferno", vmin=vmin, vmax=vmax)
        ax.set_title(title, fontsize=11)
        ax.set_xticks([])
        ax.set_yticks([])
    fig.colorbar(im, ax=axes[1], fraction=0.046, pad=0.04, label="Surface temperature (deg C)")

    ax = axes[2]
    ax.plot(baseline.hours, baseline.city_mean_c, label="City mean (baseline)",
            color="#c0392b", lw=2)
    ax.plot(mitigated.hours, mitigated.city_mean_c, label="City mean (combined)",
            color="#2471a3", lw=2)
    ax.plot(baseline.hours, baseline.rural_c, label="Rural reference",
            color="#229954", lw=2, ls="--")
    ax.plot(baseline.hours, baseline.air_temp_c, label="Air temperature",
            color="#7d3c98", lw=1.2, ls=":")
    ax.set_xlabel("Hour of day")
    ax.set_ylabel("Temperature (deg C)")
    ax.set_title("Diurnal cycle: city vs rural (UHI = gap)", fontsize=11)
    ax.set_xlim(0, 24)
    ax.set_xticks(range(0, 25, 4))
    ax.grid(alpha=0.3)
    ax.legend(fontsize=8, loc="upper left")

    b, m = baseline.summary(), mitigated.summary()
    fig.suptitle(
        f"Urban heat island model — peak UHI {b['uhi_max_c']:.2f} C baseline, "
        f"combined mitigation peak delta {m['max_c'] - b['max_c']:.2f} C",
        fontsize=12)
    fig.subplots_adjust(left=0.04, right=0.97, top=0.86, bottom=0.14, wspace=0.35)
    return fig


def save_preview(baseline: SimulationResult, mitigated: SimulationResult,
                 path: str | Path, hour: float = 15.0) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig = preview_figure(baseline, mitigated, hour)
    fig.savefig(path, dpi=140)
    plt.close(fig)
    return path
