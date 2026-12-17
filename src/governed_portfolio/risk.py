import numpy as np
import pandas as pd

from governed_portfolio.analytics import daily_returns

TRADING_DAYS_PER_YEAR = 252


def annualized_volatility(returns: pd.DataFrame) -> pd.Series:
    return returns.std(ddof=1) * np.sqrt(TRADING_DAYS_PER_YEAR)


def max_drawdown(close_prices: pd.DataFrame) -> pd.Series:
    running_peak = close_prices.cummax()
    drawdown = close_prices / running_peak - 1
    return drawdown.min()


def beta_to_benchmark(returns: pd.DataFrame, benchmark: str = "SPY") -> pd.Series:
    benchmark_returns = returns[benchmark].dropna()
    variance = benchmark_returns.var(ddof=1)
    if variance == 0:
        raise ValueError("Benchmark variance is zero")
    betas = {}
    for symbol in returns.columns:
        paired = pd.concat([returns[symbol], benchmark_returns], axis=1).dropna()
        covariance = paired.iloc[:, 0].cov(paired.iloc[:, 1])
        betas[symbol] = covariance / variance
    return pd.Series(betas)


def risk_summary(close_prices: pd.DataFrame, benchmark: str = "SPY") -> pd.DataFrame:
    returns = daily_returns(close_prices)
    summary = pd.DataFrame(
        {
            "latest_close": close_prices.iloc[-1],
            "total_return": close_prices.iloc[-1] / close_prices.iloc[0] - 1,
            "annualized_volatility": annualized_volatility(returns),
            "max_drawdown": max_drawdown(close_prices),
            "correlation_to_spy": returns.corrwith(returns[benchmark]),
            "beta_to_spy": beta_to_benchmark(returns, benchmark),
        }
    )
    return summary.sort_values("annualized_volatility", ascending=False)