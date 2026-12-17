from pathlib import Path

import pandas as pd

from governed_portfolio.portfolio import load_portfolio_config
from governed_portfolio.risk import risk_summary
from governed_portfolio.risk_report import load_close_prices
from governed_portfolio.systemic import stress_scenarios


def export_sample_aggregates(folder: str = "data/sample") -> dict:
    output = Path(folder)
    output.mkdir(parents=True, exist_ok=True)

    prices = load_close_prices()
    summary = risk_summary(prices, benchmark="SPY").round(6)
    summary.to_csv(output / "risk_summary_sample.csv")

    config = load_portfolio_config()
    weights = pd.Series(
        {item["symbol"]: item["target_weight"] for item in config["holdings"]}
    )
    scenarios = stress_scenarios(weights, summary["beta_to_spy"]).round(6)
    scenarios.to_csv(output / "stress_scenarios_sample.csv", index=False)

    metadata = pd.DataFrame(
        [
            {
                "source": "Alpaca Basic free plan",
                "feed": "iex",
                "adjustment": "split",
                "symbols": len(prices.columns),
                "trading_days": len(prices),
                "start_date": str(prices.index.min()),
                "end_date": str(prices.index.max()),
                "note": "Aggregates only; raw licensed bars are not redistributed.",
            }
        ]
    )
    metadata.to_csv(output / "sample_metadata.csv", index=False)

    return {
        "risk_summary_rows": len(summary),
        "stress_scenario_rows": len(scenarios),
        "folder": str(output),
    }


def main() -> None:
    print(export_sample_aggregates())


if __name__ == "__main__":
    main()