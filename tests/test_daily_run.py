import pytest

from governed_portfolio.daily_run import DAILY_STEPS, run_daily


def test_daily_plan_order_and_no_trading_step():
    assert DAILY_STEPS[0].endswith("ingestion")
    assert DAILY_STEPS[-1].endswith("ai_governance")
    assert not any("decision" in step or "order" in step for step in DAILY_STEPS)


def test_daily_dry_run_does_not_execute():
    calls = []
    completed = run_daily(execute=False, runner=lambda command: calls.append(command) or 0)
    assert completed == DAILY_STEPS
    assert calls == []


def test_daily_execute_stops_on_failure():
    def failing_runner(command):
        return 1 if command[-1].endswith("quality") else 0

    with pytest.raises(RuntimeError, match="quality"):
        run_daily(execute=True, runner=failing_runner)