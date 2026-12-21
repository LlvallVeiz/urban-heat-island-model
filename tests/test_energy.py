import numpy as np
import pytest

from uhi.energy import (closure_residual, latent_heat, net_radiation,
                        sensible_heat, step_temperature)

KW = dict(albedo=0.2, emissivity=0.95, et_fraction=0.3,
          heat_capacity=800_000.0, convective_coeff=15.0,
          anthropogenic_wm2=10.0, solar_wm2=800.0,
          longwave_down_wm2=420.0, t_air_k=301.0, dt_seconds=120.0)


def test_albedo_one_absorbs_no_solar():
    assert net_radiation(300.0, 1.0, 0.95, 900.0, 400.0) == pytest.approx(
        net_radiation(300.0, 1.0, 0.95, 0.0, 400.0))


def test_darker_surface_gains_more_radiation():
    assert net_radiation(300.0, 0.1, 0.95, 800.0, 400.0) > \
        net_radiation(300.0, 0.6, 0.95, 800.0, 400.0)


def test_latent_heat_zero_when_radiation_negative():
    assert latent_heat(-50.0, 0.8) == 0.0
    assert latent_heat(200.0, 0.5) == pytest.approx(100.0)


def test_sensible_heat_sign():
    assert sensible_heat(310.0, 300.0, 15.0) > 0
    assert sensible_heat(290.0, 300.0, 15.0) < 0
    assert sensible_heat(300.0, 300.0, 15.0) == 0.0


def test_step_warms_under_strong_sun_and_closes():
    new_ts, fluxes = step_temperature(300.0, **KW)
    assert new_ts > 300.0
    assert closure_residual(fluxes) < 1e-9


def test_step_cools_on_clear_night():
    kw = dict(KW, solar_wm2=0.0, anthropogenic_wm2=0.0, longwave_down_wm2=320.0)
    new_ts, _ = step_temperature(300.0, **kw)
    assert new_ts < 300.0


def test_more_thermal_inertia_smaller_step():
    light, _ = step_temperature(300.0, **dict(KW, heat_capacity=200_000.0))
    heavy, _ = step_temperature(300.0, **dict(KW, heat_capacity=4_000_000.0))
    assert abs(float(heavy) - 300.0) < abs(float(light) - 300.0)


def test_array_step_and_closure():
    rng = np.random.default_rng(3)
    ts = 300.0 + rng.normal(0, 4, (8, 8))
    new_ts, fluxes = step_temperature(ts, **dict(KW, albedo=rng.uniform(0, 0.6, (8, 8))))
    assert new_ts.shape == (8, 8)
    assert closure_residual(fluxes) < 1e-9
