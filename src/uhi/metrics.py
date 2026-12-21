"""Summary metrics over temperature time series."""
from __future__ import annotations

import numpy as np


def degree_hours(hours, temps_c, threshold_c: float) -> float:
    """Integral of max(T - threshold, 0) over time, degree-hours."""
    hours = np.asarray(hours, dtype=float)
    excess = np.maximum(np.asarray(temps_c, dtype=float) - threshold_c, 0.0)
    if len(hours) < 2:
        return 0.0
    trapz = getattr(np, "trapezoid", None) or np.trapz  # numpy >=2 / <2
    return float(trapz(excess, hours))


def series_stats(hours, temps_c) -> dict:
    temps = np.asarray(temps_c, dtype=float)
    hours = np.asarray(hours, dtype=float)
    peak_idx = int(np.argmax(temps))
    return {
        "mean_c": float(np.mean(temps)),
        "min_c": float(np.min(temps)),
        "max_c": float(np.max(temps)),
        "peak_hour": float(hours[peak_idx]),
        "diurnal_amplitude_c": float(np.max(temps) - np.min(temps)),
    }


def uhi_stats(uhi_c) -> dict:
    """UHI intensity = city-mean surface T minus rural-reference surface T."""
    uhi = np.asarray(uhi_c, dtype=float)
    return {
        "uhi_mean_c": float(np.mean(uhi)),
        "uhi_max_c": float(np.max(uhi)),
        "uhi_min_c": float(np.min(uhi)),
    }


def rank_classes(class_mean_c: dict[str, float]) -> list[tuple[str, float]]:
    """Classes sorted hottest-first by mean surface temperature."""
    return sorted(class_mean_c.items(), key=lambda kv: kv[1], reverse=True)
