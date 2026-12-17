import pandas as pd
import pytest

from governed_portfolio.systemic import (
    beta_shock_return,
    direct_shock_return,
    portfolio_beta,
)


def test_portfolio_beta_weighted_average():
    weights = pd.Series({"SPY": 0.60, "NVDA": 0.40})
    betas = pd.Series({"SPY": 1.0, "NVDA": 2.5})
    assert portfolio_beta(weights, betas) == pytest.approx(1.6)


def test_beta_shock_return():
    weights = pd.Series({"SPY": 0.60, "NVDA": 0.40})
    betas = pd.Series({"SPY": 1.0, "NVDA": 2.5})
    assert beta_shock_return(weights, betas, -0.10) == pytest.approx(-0.16)


def test_direct_shock_return():
    weights = pd.Series({"TLT": 0.08, "GLD": 0.07, "SPY": 0.85})
    result = direct_shock_return(weights, {"TLT": -0.12, "GLD": -0.04})
    assert result == pytest.approx(-0.0124)