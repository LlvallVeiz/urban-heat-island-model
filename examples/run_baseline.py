#!/usr/bin/env python3.12
"""Run the baseline simulation and print the headline numbers."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from uhi import SimulationConfig, describe_city, run_simulation  # noqa: E402
from uhi.metrics import rank_classes  # noqa: E402

result = run_simulation(SimulationConfig())
s = result.summary()
print(describe_city(result.grid))
print(f"\nCity-mean surface T {s['mean_c']:.2f} C, peak {s['max_c']:.2f} C "
      f"at {s['peak_hour']:.1f}h")
print(f"UHI intensity: mean {s['uhi_mean_c']:.2f} C, peak {s['uhi_max_c']:.2f} C")
print("Classes by daily-mean surface T:")
for name, temp in rank_classes(s["class_daily_mean_c"]):
    print(f"  {name:<12s} {temp:5.2f} C (peak {s['class_peak_c'][name]:.2f} C)")
