#!/usr/bin/env python3.12
"""Generate assets/preview.png from a real baseline vs combined-mitigation run."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from uhi.config import SimulationConfig  # noqa: E402
from uhi.plotting import save_preview  # noqa: E402
from uhi.scenarios import run_scenarios  # noqa: E402


def main() -> int:
    config = SimulationConfig()  # default 48x48 synthetic city, seed 42
    results, rows = run_scenarios(config, coverage=0.8,
                                  names=["baseline", "combined"])
    out = save_preview(results["baseline"], results["combined"],
                       ROOT / "assets" / "preview.png", hour=15.0)
    for row in rows:
        print(f"{row['scenario']}: mean {row['city_mean_c']:.2f} C, "
              f"peak {row['city_peak_c']:.2f} C, peak UHI {row['uhi_max_c']:.2f} C, "
              f"delta peak {row['delta_peak_c']:+.2f} C")
    print(f"Preview written to {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
