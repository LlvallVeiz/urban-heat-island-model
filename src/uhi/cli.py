"""Command-line interface: simulate / scenarios / sensitivity / report /
validate / grid-info."""
from __future__ import annotations

import argparse
import json
import sys
from dataclasses import replace

from .city import describe_city, generate_city
from .config import SimulationConfig
from .metrics import rank_classes
from .report import write_report
from .scenarios import SCENARIO_NAMES, run_scenarios
from .sensitivity import sensitivity_sweep
from .simulation import run_simulation
from .validation import validation_report


def _add_common(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--grid-size", type=int, default=None)
    parser.add_argument("--seed", type=int, default=None)
    parser.add_argument("--solar-peak", type=float, default=None,
                        help="peak solar irradiance, W/m2")
    parser.add_argument("--air-temp-mean", type=float, default=None,
                        help="mean air temperature, deg C")
    parser.add_argument("--config", default=None, help="JSON config file")
    parser.add_argument("--json", action="store_true", help="emit JSON")


def _config_from_args(args) -> SimulationConfig:
    config = (SimulationConfig.from_json_file(args.config)
              if getattr(args, "config", None) else SimulationConfig())
    overrides = {}
    if getattr(args, "grid_size", None) is not None:
        overrides["grid_size"] = args.grid_size
    if getattr(args, "seed", None) is not None:
        overrides["seed"] = args.seed
    if getattr(args, "solar_peak", None) is not None:
        overrides["solar_peak_wm2"] = args.solar_peak
    if getattr(args, "air_temp_mean", None) is not None:
        overrides["air_temp_mean_c"] = args.air_temp_mean
    return replace(config, **overrides) if overrides else config


def _cmd_simulate(args) -> int:
    config = _config_from_args(args)
    result = run_simulation(config)
    s = result.summary()
    if args.json:
        print(json.dumps(s, indent=2))
        return 0
    print(describe_city(result.grid))
    print(f"\nBaseline diurnal simulation ({config.grid_size}x{config.grid_size} grid):")
    print(f"  City-mean surface T : {s['mean_c']:.2f} C "
          f"(min {s['min_c']:.2f}, peak {s['max_c']:.2f} C at {s['peak_hour']:.1f}h)")
    print(f"  Rural-reference mean: {s['rural_mean_c']:.2f} C")
    print(f"  UHI intensity       : mean {s['uhi_mean_c']:.2f} C, "
          f"peak {s['uhi_max_c']:.2f} C")
    print("  Hottest classes (daily mean): " + ", ".join(
        f"{n} {t:.1f} C" for n, t in rank_classes(s["class_daily_mean_c"])[:3]))
    print(f"  Energy-balance closure residual: "
          f"{s['max_closure_residual_wm2']:.2e} W/m2")
    return 0


def _cmd_scenarios(args) -> int:
    config = _config_from_args(args)
    _, rows = run_scenarios(config, coverage=args.coverage)
    if args.json:
        print(json.dumps(rows, indent=2))
        return 0
    print(f"Mitigation scenarios (coverage {args.coverage:.0%}):")
    print(f"  {'scenario':<18s} {'mean C':>7s} {'peak C':>7s} {'dMean':>7s} "
          f"{'dPeak':>7s} {'peakUHI':>8s} {'est kWh/m2/d':>13s}")
    for r in rows:
        print(f"  {r['scenario']:<18s} {r['city_mean_c']:7.2f} {r['city_peak_c']:7.2f} "
              f"{r['delta_mean_c']:+7.2f} {r['delta_peak_c']:+7.2f} "
              f"{r['uhi_max_c']:8.2f} {r['est_cooling_kwh_saved_per_m2_day']:13.4f}")
    print("  Energy column is a model estimate, not a measurement.")
    return 0


def _cmd_sensitivity(args) -> int:
    config = _config_from_args(args)
    rows = sensitivity_sweep(config)
    if args.json:
        print(json.dumps(rows, indent=2))
        return 0
    print("One-at-a-time sensitivity (city peak temperature):")
    current = None
    for r in rows:
        if r["parameter"] != current:
            current = r["parameter"]
            print(f"  {current} (slope {r['peak_slope_per_unit']:+.3f} C per unit):")
        print(f"    {r['value']:>8g} -> peak {r['city_peak_c']:.2f} C, "
              f"mean {r['city_mean_c']:.2f} C, peak UHI {r['uhi_max_c']:.2f} C")
    return 0


def _cmd_report(args) -> int:
    config = _config_from_args(args)
    results, rows = run_scenarios(config, coverage=args.coverage)
    path = write_report(results, rows, args.output, coverage=args.coverage)
    print(f"Report written to {path}")
    return 0


def _cmd_validate(args) -> int:
    print(validation_report())
    return 0


def _cmd_grid_info(args) -> int:
    config = _config_from_args(args)
    print(describe_city(generate_city(config.grid_size, config.seed)))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="uhi", description="Urban heat island model (synthetic city, "
                                "surface energy balance, mitigation scenarios).")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("simulate", help="run the baseline diurnal simulation")
    _add_common(p); p.set_defaults(func=_cmd_simulate)

    p = sub.add_parser("scenarios", help="compare mitigation scenarios")
    _add_common(p)
    p.add_argument("--coverage", type=float, default=0.8)
    p.set_defaults(func=_cmd_scenarios)

    p = sub.add_parser("sensitivity", help="one-at-a-time sensitivity sweep")
    _add_common(p); p.set_defaults(func=_cmd_sensitivity)

    p = sub.add_parser("report", help="write a Markdown/HTML report")
    _add_common(p)
    p.add_argument("--coverage", type=float, default=0.8)
    p.add_argument("--output", default="report.md")
    p.set_defaults(func=_cmd_report)

    p = sub.add_parser("validate", help="run physics validation checks")
    p.set_defaults(func=_cmd_validate)

    p = sub.add_parser("grid-info", help="describe the synthetic city grid")
    _add_common(p); p.set_defaults(func=_cmd_grid_info)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return args.func(args)
    except (ValueError, KeyError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
