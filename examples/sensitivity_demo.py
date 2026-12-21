#!/usr/bin/env python3.12
"""One-at-a-time sensitivity sweep: which lever moves peak temperature most?"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from uhi import SimulationConfig, sensitivity_sweep  # noqa: E402

rows = sensitivity_sweep(SimulationConfig(),
                         parameters=["albedo_delta", "et_delta", "wind_factor"])
current = None
for r in rows:
    if r["parameter"] != current:
        current = r["parameter"]
        print(f"\n{current} (peak-T slope {r['peak_slope_per_unit']:+.2f} C per unit):")
    print(f"  {r['value']:>6g} -> peak {r['city_peak_c']:.2f} C, "
          f"peak UHI {r['uhi_max_c']:.2f} C")
