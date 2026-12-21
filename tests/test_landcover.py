import pytest

from uhi.landcover import CLASS_NAMES, LAND_COVER, RURAL_REFERENCE, get_params


def test_six_classes_present():
    assert CLASS_NAMES == ["water", "park", "residential", "commercial",
                           "industrial", "road"]


def test_params_in_physical_ranges():
    for p in list(LAND_COVER.values()) + [RURAL_REFERENCE]:
        assert 0 <= p.albedo <= 1
        assert 0 <= p.emissivity <= 1
        assert 0 <= p.et_fraction <= 1
        assert p.heat_capacity > 0


def test_water_has_most_thermal_inertia():
    assert LAND_COVER["water"].heat_capacity == max(
        p.heat_capacity for p in LAND_COVER.values())


def test_road_darkest_and_driest():
    dry = [p for n, p in LAND_COVER.items() if n != "water"]
    assert LAND_COVER["road"].albedo == min(p.albedo for p in dry)
    assert LAND_COVER["road"].et_fraction < LAND_COVER["park"].et_fraction


def test_invalid_params_rejected():
    with pytest.raises(ValueError):
        LAND_COVER["park"].with_changes(heat_capacity=-1)
    # Bounded fractions clamp instead of raising (scenario transforms rely on it).
    assert LAND_COVER["park"].with_changes(albedo=2.0).albedo == 1.0
    assert LAND_COVER["park"].with_changes(albedo=-1.0).albedo == 0.0


def test_get_params():
    assert get_params("rural") is RURAL_REFERENCE
    with pytest.raises(KeyError):
        get_params("airport")
