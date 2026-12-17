import pytest

from governed_portfolio.reliability import (
    EXPECTED_BAR_COLUMNS,
    detect_schema_drift,
    failure_drill,
    retry_with_backoff,
)


def test_retry_succeeds_after_temporary_failure():
    attempts = {"count": 0}
    delays = []

    def flaky():
        attempts["count"] += 1
        if attempts["count"] < 3:
            raise ConnectionError("temporary")
        return "ok"

    assert retry_with_backoff(flaky, sleep=delays.append) == "ok"
    assert delays == [0.1, 0.2]


def test_retry_raises_after_max_attempts():
    def always_fails():
        raise ConnectionError("down")

    with pytest.raises(RuntimeError):
        retry_with_backoff(always_fails, max_attempts=2, sleep=lambda _delay: None)


def test_schema_drift_detects_missing_and_extra():
    assert detect_schema_drift(EXPECTED_BAR_COLUMNS)["drift_detected"] is False
    drift = detect_schema_drift({"symbol", "close", "new_field"})
    assert drift["drift_detected"] is True
    assert "open" in drift["missing_columns"]
    assert drift["extra_columns"] == ["new_field"]


def test_failure_drill_quarantines_bad_records():
    result = failure_drill()
    assert result["valid"] == ["SPY"]
    assert len(result["quarantined"]) == 2