# Validation

`python -m uhi validate` runs physics checks with known expected behaviour
(not fits to observations):

1. **Albedo = 1 absorbs no solar radiation** — net radiation identical with
   and without sun.
2. **Solar irradiance is exactly zero at night.**
3. **Single-step energy balance closes** — max |Rn + Q_F − H − LE − storage|
   at floating-point noise level.
4. **Full-day energy balance closes** over the whole grid and day.
5. **Temperatures finite and physically bounded.**
6. **Uniform rural-parameter city has zero UHI** — identical physics to the
   reference must give identical temperature.
7. **Higher albedo lowers peak temperature** (monotone, three levels).
8. **Higher evapotranspiration lowers peak temperature.**
9. **Water's diurnal amplitude < road's** (thermal inertia check).
10. **Baseline peak UHI is positive** (sign check).
11. **Spin-up independence** — two extra spin-up days move the daily mean by
    < 0.05 °C.

The pytest suite additionally covers parameter validation, city generation
determinism, forcing curves, scenario transform logic (coverage scaling,
class selectivity), sensitivity monotonicity, report contents (including the
model-estimate labelling), and the CLI end to end.

What validation does **not** claim: agreement with any real city's measured
temperatures. That would require calibration against observations, which is
out of scope for a synthetic-city model — see Limitations in the README.
