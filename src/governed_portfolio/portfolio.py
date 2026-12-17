from pathlib import Path

import pandas as pd
import yaml

from governed_portfolio.risk_report import load_close_prices


def load_portfolio_config(path: str = "config/portfolio.yaml") -> dict:
    config = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    holdings = config["holdings"]
    total_weight = sum(item["target_weight"] for item in holdings)
    total_weight += config.get("cash_target_weight", 0.0)
    if abs(total_weight - 1.0) > 1e-9:
        raise ValueError(f"Target weights must sum to 1.0, got {total_weight}")
    symbols = [item["symbol"] for item in holdings]
    if len(symbols) != len(set(symbols)):
        raise ValueError("Duplicate holding symbols are not allowed")
    max_weight = config["max_single_holding_weight"]
    for item in holdings:
        if item["target_weight"] > max_weight:
            raise ValueError(f"{item['symbol']} exceeds max single holding weight")
    return config


def allocation_preview(config: dict, latest_prices: pd.Series, equity: float) -> pd.DataFrame:
    rows = []
    for item in config["holdings"]:
        symbol = item["symbol"]
        price = float(latest_prices[symbol])
        target_value = equity * float(item["target_weight"])
        rows.append(
            {
                "symbol": symbol,
                "role": item["role"],
                "target_weight": item["target_weight"],
                "latest_close": price,
                "target_value": target_value,
                "fractional_shares": target_value / price,
            }
        )
    return pd.DataFrame(rows).sort_values("target_weight", ascending=False)


def main() -> None:
    config = load_portfolio_config()
    prices = load_close_prices()
    latest_prices = prices.iloc[-1]
    preview = allocation_preview(config, latest_prices, equity=100_000.0)
    pd.set_option("display.width", 160)
    print("DRY RUN ONLY - no orders will be placed")
    print(f"Latest price date: {prices.index.max()}")
    print(preview.round(4).to_string(index=False))
    print(f"Total target value: {preview['target_value'].sum():,.2f}")


if __name__ == "__main__":
    main()