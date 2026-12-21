"""Physical constants and transparent model-estimate coefficients."""

SIGMA = 5.670374419e-8  # Stefan-Boltzmann constant, W m-2 K-4 (exact SI-derived value)
CELSIUS_TO_KELVIN = 273.15
SECONDS_PER_HOUR = 3600.0

# --- Coefficients used ONLY for the clearly-labelled energy/CO2 *estimates* ---
# These are order-of-magnitude planning assumptions, not measurements.
# Avoided cooling electricity per square metre of city area per degree-hour
# of city-mean surface-temperature reduction above the comfort threshold.
COOLING_KWH_PER_M2_PER_DEGREE_HOUR = 0.0015
# Grid emission factor assumption, kg CO2 per kWh (varies strongly by grid).
GRID_CO2_KG_PER_KWH = 0.70
COMFORT_THRESHOLD_C = 26.0
