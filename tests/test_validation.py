from uhi.validation import run_validation, validation_report


def test_all_validation_checks_pass():
    checks = run_validation()
    failed = [c for c in checks if not c["passed"]]
    assert not failed, failed
    assert len(checks) >= 10


def test_validation_report_text():
    text = validation_report()
    assert "PASS" in text
    assert "checks passed" in text
