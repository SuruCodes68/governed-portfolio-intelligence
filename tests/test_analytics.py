import pandas as pd
import pytest

from governed_portfolio.analytics import daily_returns, portfolio_weights, weight_drift


def test_daily_returns():
    prices = pd.DataFrame({"SPY": [100.0, 110.0, 99.0]})
    returns = daily_returns(prices)
    assert pd.isna(returns.loc[0, "SPY"])
    assert returns.loc[1, "SPY"] == pytest.approx(0.10)
    assert returns.loc[2, "SPY"] == pytest.approx(-0.10)


def test_portfolio_weights_sum_to_one():
    values = pd.Series({"AAPL": 30000.0, "SPY": 70000.0})
    weights = portfolio_weights(values)
    assert weights["AAPL"] == pytest.approx(0.30)
    assert weights.sum() == pytest.approx(1.0)


def test_weight_drift():
    current = pd.Series({"AAPL": 0.30, "SPY": 0.70})
    target = pd.Series({"AAPL": 0.25, "SPY": 0.75})
    drift = weight_drift(current, target)
    assert drift["AAPL"] == pytest.approx(0.05)
    assert drift["SPY"] == pytest.approx(-0.05)


def test_non_positive_price_is_rejected():
    prices = pd.DataFrame({"SPY": [100.0, 0.0]})
    with pytest.raises(ValueError, match="positive"):
        daily_returns(prices)