import pandas as pd
import pytest

from governed_portfolio.portfolio import allocation_preview, load_portfolio_config


def test_portfolio_config_weights_sum_to_one():
    config = load_portfolio_config()
    total = sum(item["target_weight"] for item in config["holdings"])
    assert total == pytest.approx(1.0)


def test_allocation_preview_values():
    config = {
        "holdings": [
            {"symbol": "SPY", "role": "core", "target_weight": 0.60},
            {"symbol": "TLT", "role": "defensive", "target_weight": 0.40},
        ]
    }
    prices = pd.Series({"SPY": 500.0, "TLT": 100.0})
    preview = allocation_preview(config, prices, equity=10_000.0)
    spy = preview.loc[preview["symbol"] == "SPY"].iloc[0]
    assert spy["target_value"] == pytest.approx(6_000.0)
    assert spy["fractional_shares"] == pytest.approx(12.0)