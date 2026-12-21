"""Markdown / HTML report generation from scenario comparison rows."""
from __future__ import annotations

import html
from pathlib import Path

from .city import describe_city
from .landcover import CLASS_NAMES, default_params
from .metrics import rank_classes
from .scenarios import SCENARIOS
from .simulation import SimulationResult

_ESTIMATE_NOTE = (
    "Energy and CO2 columns are *model estimates* from transparent "
    "order-of-magnitude coefficients (see `src/uhi/constants.py`), not "
    "measurements. Temperatures are simulated surface temperatures of a "
    "synthetic city, not observations of a real place."
)


def _fmt(value: float, digits: int = 2) -> str:
    return f"{value:.{digits}f}"


def markdown_report(results: dict[str, SimulationResult], rows: list[dict],
                    coverage: float = 0.8) -> str:
    baseline = results["baseline"]
    s = baseline.summary()
    titles = {sc.name: sc.title for sc in SCENARIOS}
    lines = [
        "# Urban Heat Island Model — Simulation Report",
        "",
        f"Synthetic {baseline.grid.shape[0]}x{baseline.grid.shape[1]} city, "
        f"mitigation coverage {coverage:.0%}, mean air temperature "
        f"{baseline.config.air_temp_mean_c:.1f} C, peak solar "
        f"{baseline.config.solar_peak_wm2:.0f} W/m2.",
        "",
        "## Baseline",
        "",
        f"- City-mean surface temperature: {_fmt(s['mean_c'])} C "
        f"(peak {_fmt(s['max_c'])} C at {s['peak_hour']:.1f}h)",
        f"- Rural-reference mean: {_fmt(s['rural_mean_c'])} C",
        f"- UHI intensity: mean {_fmt(s['uhi_mean_c'])} C, "
        f"peak {_fmt(s['uhi_max_c'])} C",
        f"- Max energy-balance closure residual: "
        f"{s['max_closure_residual_wm2']:.2e} W/m2",
        "",
        "### Hottest land-cover classes (daily mean surface T)",
        "",
    ]
    for name, temp in rank_classes(s["class_daily_mean_c"]):
        lines.append(f"- {name}: {_fmt(temp)} C (peak {_fmt(s['class_peak_c'][name])} C)")
    lines += [
        "",
        "## Mitigation scenarios vs baseline",
        "",
        "| Scenario | City mean (C) | Peak (C) | dMean (C) | dPeak (C) | "
        "Peak UHI (C) | Est. cooling saved (kWh/m2/day) | Est. CO2 saved (kg/m2/day) |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for row in rows:
        lines.append(
            f"| {titles.get(row['scenario'], row['scenario'])} "
            f"| {_fmt(row['city_mean_c'])} | {_fmt(row['city_peak_c'])} "
            f"| {_fmt(row['delta_mean_c'])} | {_fmt(row['delta_peak_c'])} "
            f"| {_fmt(row['uhi_max_c'])} "
            f"| {_fmt(row['est_cooling_kwh_saved_per_m2_day'], 4)} "
            f"| {_fmt(row['est_co2_kg_saved_per_m2_day'], 4)} |")
    lines += ["", f"> {_ESTIMATE_NOTE}", "", "## City composition", "",
              "```", describe_city(baseline.grid), "```", "",
              "## Surface parameters (baseline)", "",
              "| Class | Albedo | Emissivity | ET fraction | Heat capacity (MJ/m2/K) | "
              "Convective coeff (W/m2/K) | Anthropogenic peak (W/m2) |",
              "|---|---|---|---|---|---|---|"]
    params = default_params()
    for name in CLASS_NAMES:
        p = params[name]
        lines.append(f"| {name} | {p.albedo:.2f} | {p.emissivity:.2f} | "
                     f"{p.et_fraction:.2f} | {p.heat_capacity / 1e6:.2f} | "
                     f"{p.convective_coeff:.0f} | {p.anthropogenic_peak:.0f} |")
    lines.append("")
    return "\n".join(lines)


def html_report(results: dict[str, SimulationResult], rows: list[dict],
                coverage: float = 0.8) -> str:
    md = markdown_report(results, rows, coverage)
    # Minimal, dependency-free rendering: keep the Markdown tables readable
    # by wrapping the report in <pre> inside a styled page. The Markdown file
    # is the primary artefact; HTML is a shareable snapshot.
    body = html.escape(md)
    return (
        "<!DOCTYPE html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">"
        "<title>Urban Heat Island Model — Simulation Report</title>"
        "<style>body{font-family:system-ui,sans-serif;max-width:960px;"
        "margin:2rem auto;padding:0 1rem;line-height:1.5}"
        "pre{white-space:pre-wrap;background:#f6f6f6;padding:1rem;"
        "border-radius:8px}</style></head><body>"
        f"<pre>{body}</pre></body></html>\n"
    )


def write_report(results, rows, path: str | Path, coverage: float = 0.8) -> Path:
    path = Path(path)
    if path.suffix.lower() in (".html", ".htm"):
        content = html_report(results, rows, coverage)
    elif path.suffix.lower() in (".md", ".markdown", ".txt"):
        content = markdown_report(results, rows, coverage)
    else:
        raise ValueError(f"unsupported report extension: {path.suffix!r} (use .md or .html)")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return path
