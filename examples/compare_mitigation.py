#!/usr/bin/env python3.12
"""Compare every mitigation scenario against the baseline."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from uhi import SimulationConfig, run_scenarios  # noqa: E402

_, rows = run_scenarios(SimulationConfig(), coverage=0.8)
print(f"{'scenario':<18s} {'dMean C':>8s} {'dPeak C':>8s} {'peak UHI C':>11s} "
      f"{'est. kWh/m2/day':>16s}")
for r in rows:
    print(f"{r['scenario']:<18s} {r['delta_mean_c']:+8.2f} {r['delta_peak_c']:+8.2f} "
          f"{r['uhi_max_c']:11.2f} {r['est_cooling_kwh_saved_per_m2_day']:16.4f}")
print("\nEnergy column is a model estimate, not a measurement.")
