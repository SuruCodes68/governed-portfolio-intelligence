import pandas as pd
import pytest

from governed_portfolio.tail_risk import expected_shortfall, historical_var


def test_historical_var_and_expected_shortfall():
    returns = pd.Series([-0.10, -0.05, 0.01, 0.02, 0.03] * 20)
    var_95 = historical_var(returns, confidence=0.95)
    es_95 = expected_shortfall(returns, confidence=0.95)
    assert var_95 == pytest.approx(0.10)
    assert es_95 == pytest.approx(0.10)


def test_tail_risk_rejects_empty_returns():
    with pytest.raises(ValueError):
        historical_var(pd.Series([], dtype=float))

def test_portfolio_returns_drops_first_nan_row():
    from governed_portfolio.tail_risk import portfolio_returns

    prices = pd.DataFrame({"SPY": [100.0, 110.0, 99.0], "TLT": [50.0, 51.0, 52.0]})
    weights = pd.Series({"SPY": 0.8, "TLT": 0.2})
    returns = portfolio_returns(prices, weights)
    assert len(returns) == 2