import numpy as np
import pytest

from uhi.city import (city_from_labels, class_fractions, describe_city,
                      generate_city, uniform_city)
from uhi.landcover import CLASS_NAMES


def test_deterministic_for_seed():
    assert np.array_equal(generate_city(32, 42), generate_city(32, 42))
    assert not np.array_equal(generate_city(32, 42), generate_city(32, 43))


def test_all_classes_present_at_default_size():
    fractions = class_fractions(generate_city(48, 42))
    assert all(f > 0 for f in fractions.values())
    assert sum(fractions.values()) == pytest.approx(1.0)


def test_residential_is_largest_class():
    fractions = class_fractions(generate_city(48, 42))
    assert max(fractions, key=fractions.get) == "residential"


def test_too_small_rejected():
    with pytest.raises(ValueError):
        generate_city(4)


def test_uniform_city():
    grid = uniform_city("park", 6)
    assert grid.shape == (6, 6)
    assert class_fractions(grid)["park"] == 1.0
    with pytest.raises(KeyError):
        uniform_city("moon")


def test_city_from_labels():
    grid = city_from_labels([["water", "park"], ["road", "road"]])
    assert grid.shape == (2, 2)
    assert class_fractions(grid)["road"] == 0.5
    with pytest.raises(ValueError):
        city_from_labels([["water"], ["water", "park"]])
    with pytest.raises(KeyError):
        city_from_labels([["lava"]])


def test_describe_mentions_every_class():
    text = describe_city(generate_city(24, 1))
    for name in CLASS_NAMES:
        assert name in text
