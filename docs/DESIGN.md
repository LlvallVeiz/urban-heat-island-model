# Design

## Goals

An end-to-end, inspectable UHI model that a reviewer can run in seconds:
synthetic city → per-cell surface energy balance → diurnal cycle → UHI
intensity vs a rural reference → mitigation scenarios → sensitivity sweep →
report. Every number in the README comes from running this code.

## Architecture

```
src/uhi/
  constants.py    physical constants + labelled estimate coefficients
  landcover.py    SurfaceParams + the six land-cover classes + rural reference
  config.py       SimulationConfig (validated, JSON-loadable)
  city.py         deterministic synthetic-city generation
  atmosphere.py   diurnal forcing: solar, air T, longwave, activity profile
  energy.py       per-cell energy balance (vectorised, scalar/array agnostic)
  simulation.py   spin-up + analysis day, snapshots, class series, UHI
  scenarios.py    mitigation transforms + comparison vs baseline
  sensitivity.py  one-at-a-time sweeps with least-squares slopes
  metrics.py      degree-hours, series/UHI stats, class ranking
  validation.py   closure + limiting-case physics checks
  report.py       Markdown/HTML report generation
  plotting.py     heatmaps + diurnal curves (preview figure)
  cli.py          simulate / scenarios / sensitivity / report / validate / grid-info
```

## Key decisions

- **Surface temperature, not air temperature.** The energy balance solves for
  surface temperature per cell; air temperature is prescribed forcing. This
  keeps the model first-order and honest about what it is (surface UHI).
- **No horizontal coupling between cells.** Cells exchange energy vertically
  only. Advection between neighbourhoods is a real effect this model omits —
  listed under limitations rather than faked.
- **Explicit Euler, dt = 120 s, numpy-vectorised.** Time constants
  (C / (h + radiative derivative)) are hours, so 120 s is comfortably stable;
  a 48×48 city with 3 spin-up days runs in about a second.
- **Spin-up days.** Repeated diurnal forcing for 3 days before the analysis
  day removes dependence on the arbitrary initial temperature; validation
  checks that extra spin-up changes the answer by < 0.05 °C.
- **Scenarios as parameter transforms.** A mitigation is a pure function
  `params -> params` scaled by coverage, so scenarios compose (the combined
  package is literally the stack of the four transforms) and are unit-testable
  without running a simulation.
- **Estimates labelled as estimates.** Cooling-energy/CO₂ figures use two
  transparent coefficients in `constants.py` and are called model estimates
  in every output (CLI, report, README).
- **Deterministic synthetic city.** Seeded generation makes tests, preview
  and README numbers reproducible byte-for-byte.

## Alternatives considered

- A full urban canopy / CFD model (e.g. ENVI-met class) — far more physics,
  far less inspectable, and impossible to validate in this scope.
- Prescribing air-temperature UHI directly — hides the mechanism; the point
  of this project is that UHI *emerges* from albedo/ET/storage differences.
