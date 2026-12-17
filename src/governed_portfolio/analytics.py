import pandas as pd


def daily_returns(close_prices: pd.DataFrame) -> pd.DataFrame:
    """Simple daily returns from a date-by-symbol close-price table."""
    if close_prices.empty:
        raise ValueError("close_prices must not be empty.")
    if (close_prices <= 0).any().any():
        raise ValueError("close prices must be positive.")
    return close_prices.pct_change()


def portfolio_weights(position_values: pd.Series) -> pd.Series:
    """Each position value divided by total portfolio value."""
    if position_values.empty:
        raise ValueError("position_values must not be empty.")
    if (position_values < 0).any():
        raise ValueError("position values must not be negative.")
    total = position_values.sum()
    if total <= 0:
        raise ValueError("total portfolio value must be positive.")
    return position_values / total


def weight_drift(current_weights: pd.Series, target_weights: pd.Series) -> pd.Series:
    """Current weight minus target weight for matching symbols."""
    if set(current_weights.index) != set(target_weights.index):
        raise ValueError("current and target weights must contain the same symbols.")
    return current_weights - target_weights.reindex(current_weights.index)