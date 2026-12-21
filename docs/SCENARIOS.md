# Mitigation scenarios

Each scenario is a parameter transform scaled by `coverage` (default 80 % of
eligible surfaces treated). Deltas below are at full coverage; effective
cell-level deltas are smaller than material-level deltas because e.g. roofs
are only part of a residential cell.

| Scenario | Transform |
|---|---|
| Baseline | default parameters |
| Cool roofs | albedo +0.15 on residential/commercial/industrial |
| Urban trees | ET fraction +0.15, albedo +0.02, heat capacity +25 % on built classes + roads |
| Green roofs | ET fraction +0.15, albedo +0.03, heat capacity +40 % on built classes |
| High-albedo pavement | road albedo +0.20 |
| Combined package | all four transforms stacked |

## Reported deltas and estimates

For each scenario the comparison reports city-mean and peak surface
temperature, Δ vs baseline, peak UHI, degree-hours above 26 °C, and two
**model estimates** (not measurements):

- avoided cooling electricity, kWh per m² of city area per day
  = degree-hours saved × 0.0015 kWh/m²/degree-hour;
- avoided CO₂, kg per m² per day = kWh saved × 0.70 kg/kWh.

Both coefficients live in `src/uhi/constants.py` with comments; change them
for your grid/building stock before quoting the outputs anywhere.
