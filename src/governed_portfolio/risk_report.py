import pandas as pd
from sqlalchemy import text

from governed_portfolio.config import Settings
from governed_portfolio.ingestion import make_engine
from governed_portfolio.risk import risk_summary


def load_close_prices() -> pd.DataFrame:
    settings = Settings.from_env()
    engine = make_engine(settings)
    query = text(
        """
        SELECT trading_date, symbol, close
        FROM staging.daily_bars
        ORDER BY trading_date, symbol
        """
    )
    with engine.connect() as conn:
        frame = pd.read_sql(query, conn)
    prices = frame.pivot(index="trading_date", columns="symbol", values="close")
    return prices.astype(float).sort_index()


def main() -> None:
    prices = load_close_prices()
    summary = risk_summary(prices, benchmark="SPY")
    pd.set_option("display.width", 160)
    print(f"Rows: {len(prices)}  Symbols: {len(prices.columns)}")
    print(f"Range: {prices.index.min()} to {prices.index.max()}")
    print(summary.round(4).to_string())


if __name__ == "__main__":
    main()