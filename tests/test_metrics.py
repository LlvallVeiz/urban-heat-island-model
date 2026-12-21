import numpy as np
import pytest

from uhi.metrics import degree_hours, rank_classes, series_stats, uhi_stats


def test_degree_hours_known_triangle():
    # Excess over 26: 0, 2, 0 at hours 0,1,2 -> triangle area = 2 degree-hours.
    assert degree_hours([0, 1, 2], [26, 28, 26], 26) == pytest.approx(2.0)
    assert degree_hours([0, 1], [20, 21], 26) == 0.0
    assert degree_hours([0], [40], 26) == 0.0


def test_series_stats():
    s = series_stats([0, 6, 12, 18], [20, 24, 34, 28])
    assert s["max_c"] == 34 and s["peak_hour"] == 12
    assert s["diurnal_amplitude_c"] == 14
    assert s["mean_c"] == pytest.approx(26.5)


def test_uhi_stats():
    s = uhi_stats(np.array([-1.0, 2.0, 5.0]))
    assert s["uhi_max_c"] == 5.0 and s["uhi_min_c"] == -1.0
    assert s["uhi_mean_c"] == pytest.approx(2.0)


def test_rank_classes_hottest_first():
    ranked = rank_classes({"park": 28.0, "road": 36.0, "water": 27.0})
    assert [n for n, _ in ranked] == ["road", "park", "water"]
