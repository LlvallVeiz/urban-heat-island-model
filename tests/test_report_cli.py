import json

import pytest

from uhi.cli import main
from uhi.report import html_report, markdown_report, write_report
from uhi.scenarios import run_scenarios


@pytest.fixture(scope="module")
def report_data(small_config, small_grid):
    return run_scenarios(small_config, small_grid, coverage=0.8,
                         names=["baseline", "combined"])


def test_markdown_report_contents(report_data):
    results, rows = report_data
    md = markdown_report(results, rows)
    assert "# Urban Heat Island Model" in md
    assert "UHI intensity" in md
    assert "model estimates" in md  # energy/CO2 labelling must survive
    assert "Combined package" in md


def test_html_report_escapes_and_wraps(report_data):
    results, rows = report_data
    page = html_report(results, rows)
    assert page.startswith("<!DOCTYPE html>")
    assert "Urban Heat Island Model" in page


def test_write_report_extensions(report_data, tmp_path):
    results, rows = report_data
    md_path = write_report(results, rows, tmp_path / "r.md")
    html_path = write_report(results, rows, tmp_path / "r.html")
    assert md_path.read_text().startswith("# Urban")
    assert "<html" in html_path.read_text()
    with pytest.raises(ValueError):
        write_report(results, rows, tmp_path / "r.pdf")


def test_cli_simulate_and_grid_info(capsys):
    assert main(["simulate", "--grid-size", "16"]) == 0
    out = capsys.readouterr().out
    assert "UHI intensity" in out
    assert main(["grid-info", "--grid-size", "16"]) == 0
    assert "residential" in capsys.readouterr().out


def test_cli_scenarios_json(capsys):
    assert main(["scenarios", "--grid-size", "16", "--json"]) == 0
    rows = json.loads(capsys.readouterr().out)
    assert {r["scenario"] for r in rows} >= {"baseline", "combined"}


def test_cli_validate(capsys):
    assert main(["validate"]) == 0
    assert "checks passed" in capsys.readouterr().out


def test_cli_report_file(tmp_path, capsys):
    target = tmp_path / "out.md"
    assert main(["report", "--grid-size", "16", "--output", str(target)]) == 0
    assert target.exists()
    assert "Report written" in capsys.readouterr().out
