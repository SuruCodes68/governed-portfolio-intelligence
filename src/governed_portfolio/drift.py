import pandas as pd
from sqlalchemy import create_engine, text

from governed_portfolio.config import Settings
from governed_portfolio.portfolio import load_portfolio_config


def latest_account_state() -> tuple[float, float, pd.DataFrame]:
    settings = Settings.from_env()
    engine = create_engine(settings.database_url)
    with engine.connect() as connection:
        account = connection.execute(
            text(
                """
                SELECT cash, equity
                FROM staging.account_snapshots
                ORDER BY captured_at DESC
                LIMIT 1
                """
            )
        ).mappings().one()
        positions = pd.read_sql(
            text(
                """
                SELECT symbol, market_value
                FROM staging.position_snapshots
                WHERE snapshot_id = (
                    SELECT snapshot_id
                    FROM staging.account_snapshots
                    ORDER BY captured_at DESC
                    LIMIT 1
                )
                """
            ),
            connection,
        )
    return float(account["cash"]), float(account["equity"]), positions


def build_drift_report(
    cash: float,
    equity: float,
    positions: pd.DataFrame,
    config: dict | None = None,
) -> pd.DataFrame:
    config = config or load_portfolio_config()
    targets = {item["symbol"]: item["target_weight"] for item in config["holdings"]}
    targets["CASH"] = config.get("cash_target_weight", 0.0)
    values = {symbol: 0.0 for symbol in targets}
    values["CASH"] = cash
    for row in positions.itertuples(index=False):
        values[row.symbol] = float(row.market_value)

    rows = []
    threshold = config["drift_alert_threshold"]
    for symbol, target_weight in targets.items():
        current_value = values.get(symbol, 0.0)
        current_weight = current_value / equity if equity else 0.0
        drift = current_weight - target_weight
        rows.append(
            {
                "symbol": symbol,
                "current_value": round(current_value, 2),
                "current_weight": round(current_weight, 4),
                "target_weight": target_weight,
                "drift": round(drift, 4),
                "alert": abs(drift) >= threshold,
            }
        )
    return pd.DataFrame(rows).sort_values("drift")


def main() -> None:
    cash, equity, positions = latest_account_state()
    report = build_drift_report(cash, equity, positions)
    print(f"Cash: {cash:.2f}")
    print(f"Equity: {equity:.2f}")
    print(f"Positions: {len(positions)}")
    print(report.to_string(index=False))


if __name__ == "__main__":
    main()