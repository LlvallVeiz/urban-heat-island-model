"""Per-cell surface energy balance.

For every cell, at every time step:

    C dTs/dt = Rn + Q_F - H - LE

where
    Rn = (1 - albedo) * S_down + emissivity * L_down - emissivity * sigma * Ts^4
    LE = et_fraction * max(Rn, 0)          (latent heat / evapotranspiration)
    H  = convective_coeff * (Ts - T_air)   (sensible heat)
    Q_F = anthropogenic heat flux

All fluxes are W m-2, temperatures K inside this module. The storage term
``C dTs/dt`` closes the balance by construction; :func:`closure_residual`
recomputes the residual from reported fluxes so tests can verify that claim
instead of trusting it.
"""
from __future__ import annotations

import numpy as np

from .constants import SIGMA


def net_radiation(ts_k, albedo, emissivity, solar_wm2, longwave_down_wm2):
    """Net radiation Rn, W m-2 (positive = surface gains energy)."""
    absorbed_shortwave = (1.0 - albedo) * solar_wm2
    absorbed_longwave = emissivity * longwave_down_wm2
    emitted_longwave = emissivity * SIGMA * np.asarray(ts_k, dtype=float) ** 4
    return absorbed_shortwave + absorbed_longwave - emitted_longwave


def latent_heat(rn_wm2, et_fraction):
    """Latent heat flux LE, W m-2. No evaporation from a radiatively
    cooling surface in this first-order model, hence the max(Rn, 0)."""
    return et_fraction * np.maximum(rn_wm2, 0.0)


def sensible_heat(ts_k, t_air_k, convective_coeff):
    """Sensible heat flux H, W m-2 (positive = surface heats the air)."""
    return convective_coeff * (np.asarray(ts_k, dtype=float) - t_air_k)


def step_temperature(ts_k, *, albedo, emissivity, et_fraction, heat_capacity,
                     convective_coeff, anthropogenic_wm2, solar_wm2,
                     longwave_down_wm2, t_air_k, dt_seconds):
    """Advance surface temperature one explicit-Euler step.

    Works for scalars and numpy arrays alike (all per-cell arguments may be
    arrays of the grid shape). Returns ``(new_ts_k, fluxes)`` where fluxes
    holds Rn, LE, H, Q_F and the storage flux, all W m-2.
    """
    ts = np.asarray(ts_k, dtype=float)
    rn = net_radiation(ts, albedo, emissivity, solar_wm2, longwave_down_wm2)
    le = latent_heat(rn, et_fraction)
    h = sensible_heat(ts, t_air_k, convective_coeff)
    storage = rn + anthropogenic_wm2 - h - le
    new_ts = ts + storage * dt_seconds / heat_capacity
    fluxes = {
        "net_radiation": rn,
        "latent_heat": le,
        "sensible_heat": h,
        "anthropogenic": np.asarray(anthropogenic_wm2, dtype=float),
        "storage": storage,
    }
    return new_ts, fluxes


def closure_residual(fluxes: dict) -> float:
    """Max |Rn + Q_F - H - LE - storage| over all cells, W m-2.

    Should be ~0 (floating-point noise) if the reported fluxes really close
    the energy balance.
    """
    residual = (
        np.asarray(fluxes["net_radiation"], dtype=float)
        + np.asarray(fluxes["anthropogenic"], dtype=float)
        - np.asarray(fluxes["sensible_heat"], dtype=float)
        - np.asarray(fluxes["latent_heat"], dtype=float)
        - np.asarray(fluxes["storage"], dtype=float)
    )
    return float(np.max(np.abs(residual)))
