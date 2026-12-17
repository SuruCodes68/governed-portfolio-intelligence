from datetime import UTC, datetime, timedelta

from alpaca.data.enums import Adjustment, DataFeed
from alpaca.data.historical import StockHistoricalDataClient
from alpaca.data.requests import StockBarsRequest
from alpaca.data.timeframe import TimeFrame
from alpaca.trading.client import TradingClient

from governed_portfolio.config import Settings


def get_account_summary(settings: Settings) -> dict[str, str]:
    client = TradingClient(
        settings.alpaca_api_key,
        settings.alpaca_api_secret,
        paper=settings.alpaca_paper,
    )
    account = client.get_account()
    return {
        "status": str(account.status),
        "currency": str(account.currency),
        "cash": str(account.cash),
        "equity": str(account.equity),
        "buying_power": str(account.buying_power),
    }


def get_daily_bars(settings: Settings, symbols: list[str], days: int = 30):
    client = StockHistoricalDataClient(
        settings.alpaca_api_key,
        settings.alpaca_api_secret,
    )
    end = datetime.now(UTC) - timedelta(days=1)
    start = end - timedelta(days=days)
    request = StockBarsRequest(
        symbol_or_symbols=symbols,
        timeframe=TimeFrame.Day,
        start=start,
        end=end,
        feed=DataFeed.IEX,
        adjustment=Adjustment.SPLIT,
    )
    return client.get_stock_bars(request).df


def main() -> None:
    settings = Settings.from_env()
    print("Paper account summary:")
    for key, value in get_account_summary(settings).items():
        print(f"  {key}: {value}")

    bars = get_daily_bars(settings, ["SPY", "AAPL"], days=30)
    print("\nDaily IEX bars:")
    for symbol in ["SPY", "AAPL"]:
    	print(f"\n{symbol}:")
    	print(bars.loc[symbol].tail(5).to_string())


if __name__ == "__main__":
    main()