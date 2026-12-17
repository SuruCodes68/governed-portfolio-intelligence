import pandas as pd
import pytest

from governed_portfolio.risk import beta_to_benchmark, max_drawdown


def test_max_drawdown():
    prices = pd.DataFrame({"SPY": [100.0, 120.0, 90.0, 110.0]})
    assert max_drawdown(prices)["SPY"] == pytest.approx(-0.25)


def test_beta_of_benchmark_to_itself_is_one():
    returns = pd.DataFrame(
        {
            "SPY": [0.01, -0.02, 0.03, -0.01],
            "AAPL": [0.02, -0.04, 0.06, -0.02],
        }
    )
    betas = beta_to_benchmark(returns, "SPY")
    assert betas["SPY"] == pytest.approx(1.0)
    assert betas["AAPL"] == pytest.approx(2.0)