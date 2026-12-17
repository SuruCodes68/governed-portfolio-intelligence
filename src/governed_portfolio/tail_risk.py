import pandas as pd

from governed_portfolio.analytics import daily_returns
from governed_portfolio.portfolio import load_portfolio_config
from governed_portfolio.risk_report import load_close_prices


def portfolio_returns(prices: pd.DataFrame, weights: pd.Series) -> pd.Series:
    returns = daily_returns(prices[weights.index]).dropna()
    return returns.mul(weights, axis=1).sum(axis=1)


def historical_var(returns: pd.Series, confidence: float = 0.95) -> float:
    if returns.empty:
        raise ValueError("returns cannot be empty")
    quantile = 1 - confidence
    return float(-returns.quantile(quantile))


def expected_shortfall(returns: pd.Series, confidence: float = 0.95) -> float:
    if returns.empty:
        raise ValueError("returns cannot be empty")
    threshold = returns.quantile(1 - confidence)
    tail = returns[returns <= threshold]
    return float(-tail.mean())


def correlation_breakdown(prices: pd.DataFrame, stress_days: int = 20) -> dict:
    returns = daily_returns(prices).dropna()
    full_corr = returns.corr()
    stress_returns = returns.nsmallest(stress_days, "SPY")
    stress_corr = stress_returns.corr()

    def average_off_diagonal(matrix: pd.DataFrame) -> float:
        values = []
        for i, left in enumerate(matrix.columns):
            for right in matrix.columns[i + 1 :]:
                values.append(matrix.loc[left, right])
        return float(pd.Series(values).mean())

    return {
        "full_period_avg_correlation": average_off_diagonal(full_corr),
        "stress_period_avg_correlation": average_off_diagonal(stress_corr),
        "stress_days": stress_days,
        "note": "Stress days are worst SPY return days in sample.",
    }


def main() -> None:
    prices = load_close_prices()
    config = load_portfolio_config()
    weights = pd.Series(
        {item["symbol"]: item["target_weight"] for item in config["holdings"]}
    )
    returns = portfolio_returns(prices, weights)
    print(f"Portfolio daily return observations: {len(returns)}")
    print(f"Historical VaR 95%: {historical_var(returns, 0.95):.4%}")
    print(f"Expected Shortfall 95%: {expected_shortfall(returns, 0.95):.4%}")
    print(f"Historical VaR 99%: {historical_var(returns, 0.99):.4%}")
    print(f"Expected Shortfall 99%: {expected_shortfall(returns, 0.99):.4%}")
    print(correlation_breakdown(prices[weights.index]))


if __name__ == "__main__":
    main()