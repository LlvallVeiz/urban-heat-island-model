# Model equations

For each grid cell, with surface temperature `Ts` (K):

```
C dTs/dt = Rn + Q_F - H - LE

Rn = (1 - albedo) * S_down + emissivity * L_down - emissivity * sigma * Ts^4
LE = et_fraction * max(Rn, 0)
H  = convective_coeff * wind_factor * (Ts - T_air)
Q_F = anthropogenic_peak * activity(hour)
```

- `S_down`: smooth daylight curve, peak `solar_peak_wm2` at solar noon,
  exactly zero at night.
- `L_down = atmospheric_emissivity * sigma * T_air^4` (grey atmosphere).
- `T_air`: sinusoidal diurnal cycle (mean, amplitude, peak hour configurable).
- `activity(hour)`: 0.25 at night rising to 1.0 mid-afternoon.
- `C`: areal heat capacity (thermal inertia) of the surface layer.

The rural reference is a single vegetated cell integrated with identical
forcing. **UHI intensity = city-mean surface T − rural surface T**, reported
as daily mean and peak.

## Land-cover parameters (defaults)

| Class | Albedo | Emissivity | ET fraction | C (MJ/m²/K) | h (W/m²/K) | Q_F peak (W/m²) |
|---|---|---|---|---|---|---|
| water | 0.06 | 0.97 | 0.85 | 4.20 | 12 | 0 |
| park | 0.20 | 0.97 | 0.65 | 0.90 | 14 | 2 |
| residential | 0.22 | 0.94 | 0.25 | 0.70 | 16 | 15 |
| commercial | 0.18 | 0.93 | 0.10 | 0.90 | 18 | 45 |
| industrial | 0.16 | 0.92 | 0.05 | 1.00 | 17 | 60 |
| road | 0.10 | 0.95 | 0.02 | 0.80 | 15 | 20 |
| rural (reference) | 0.23 | 0.98 | 0.70 | 1.10 | 13 | 0 |

Rationale: water is dark but evaporates strongly and has huge thermal
inertia, so it stays cool and flat; roads are dark and dry, so they heat
most; parks/rural land partition most net radiation into latent heat;
commercial/industrial cells add the most anthropogenic heat. Values are
representative literature-range choices (see RESEARCH.md), not calibrations
of a specific city.

## Numerical scheme

Explicit Euler, `dt = 120 s` default, 3 spin-up days of repeated forcing,
then one analysis day sampled every step. Snapshots of the full temperature
grid are kept at 06:00, 10:00, 15:00, 18:00 and 22:00.
