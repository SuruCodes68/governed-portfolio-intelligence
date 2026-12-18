from datetime import date

import pytest

from governed_portfolio.trading_calendar import (
    add_trading_days,
    is_trading_day,
    latest_expected_trading_day,
    trading_days_between,
)


def test_christmas_and_weekend_are_not_trading_days():
    assert not is_trading_day(date(2026, 12, 25))
    assert not is_trading_day(date(2026, 12, 26))
    assert is_trading_day(date(2026, 12, 28))


def test_add_trading_days_skips_christmas_and_weekend():
    assert add_trading_days(date(2026, 12, 24), 1) == date(2026, 12, 28)


def test_add_trading_days_skips_new_year():
    assert add_trading_days(date(2026, 12, 31), 1) == date(2027, 1, 4)


def test_trading_days_between_counts_only_trading_days():
    assert trading_days_between(date(2026, 12, 24), date(2026, 12, 28)) == 1


def test_latest_expected_trading_day_after_christmas_weekend():
    assert latest_expected_trading_day(date(2026, 12, 28)) == date(2026, 12, 24)


def test_add_trading_days_rejects_negative():
    with pytest.raises(ValueError, match="non-negative"):
        add_trading_days(date(2026, 12, 24), -1)