from datetime import date

import pandas as pd
import pytest

from governed_portfolio.outcome_review import add_business_days, evaluate_outcome


def test_add_business_days_skips_weekend():
    assert add_business_days(date(2026, 12, 18), 1) == date(2026, 12, 21)


def test_evaluate_outcome_excess_return():
    portfolio = pd.Series([100.0, 110.0, 105.0])
    benchmark = pd.Series([100.0, 102.0, 103.0])
    result = evaluate_outcome(portfolio, benchmark)
    assert result["portfolio_return"] == pytest.approx(0.05)
    assert result["benchmark_return"] == pytest.approx(0.03)
    assert result["excess_return"] == pytest.approx(0.02)