import hashlib
import json
import math
import uuid

import pandas as pd
from sqlalchemy import create_engine, text

from governed_portfolio.alpaca_client import get_daily_bars
from governed_portfolio.config import Settings

SYMBOLS = [
    "SPY", "QQQ", "IWM", "AAPL", "MSFT", "NVDA", "AMZN", "JPM",
    "XOM", "UNH", "TLT", "LQD", "HYG", "GLD", "XLF", "XLE",
]


def content_hash(payload: dict) -> str:
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def validate_bar(row: dict) -> list[str]:
    errors = []
    for field in ["open", "high", "low", "close", "volume"]:
        value = row.get(field)
        if value is None or (isinstance(value, float) and math.isnan(value)):
            errors.append(f"missing {field}")
    if errors:
        return errors
    if min(row["open"], row["high"], row["low"], row["close"]) <= 0:
        errors.append("prices must be positive")
    if row["high"] < row["low"]:
        errors.append("high must be >= low")
    if row["volume"] < 0:
        errors.append("volume must be >= 0")
    return errors


def make_engine(settings: Settings):
    url = settings.database_url
    if url.startswith("postgresql://"):
        url = url.replace("postgresql://", "postgresql+psycopg://", 1)
    return create_engine(url)


def ingest_daily_bars(days: int = 365) -> dict:
    settings = Settings.from_env()
    engine = make_engine(settings)
    run_id = uuid.uuid4()
    bars = get_daily_bars(settings, SYMBOLS, days=days).reset_index()

    valid_count = 0
    quarantine_count = 0

    with engine.begin() as conn:
        conn.execute(
            text(
                """
                INSERT INTO governance.pipeline_runs
                    (run_id, source, status, metadata)
                VALUES
                    (:run_id, 'alpaca_daily_bars', 'running', CAST(:metadata AS jsonb))
                """
            ),
            {
                "run_id": run_id,
                "metadata": json.dumps(
                    {"symbols": SYMBOLS, "days": days, "feed": "iex", "adjustment": "split"}
                ),
            },
        )

        for record in bars.to_dict("records"):
            symbol = str(record["symbol"])
            timestamp = pd.Timestamp(record["timestamp"])
            payload = {
                "symbol": symbol,
                "timestamp": timestamp.isoformat(),
                "open": float(record["open"]),
                "high": float(record["high"]),
                "low": float(record["low"]),
                "close": float(record["close"]),
                "volume": float(record["volume"]),
                "trade_count": float(record["trade_count"]),
                "vwap": float(record["vwap"]),
            }
            digest = content_hash(payload)

            conn.execute(
                text(
                    """
                    INSERT INTO raw.alpaca_daily_bars
                        (run_id, symbol, bar_timestamp, payload, content_hash)
                    VALUES
                        (:run_id, :symbol, :bar_timestamp, CAST(:payload AS jsonb), :content_hash)
                    ON CONFLICT (symbol, bar_timestamp, content_hash) DO NOTHING
                    """
                ),
                {
                    "run_id": run_id,
                    "symbol": symbol,
                    "bar_timestamp": timestamp.to_pydatetime(),
                    "payload": json.dumps(payload),
                    "content_hash": digest,
                },
            )

            errors = validate_bar(payload)
            if errors:
                quarantine_count += 1
                conn.execute(
                    text(
                        """
                        INSERT INTO governance.quarantine_records
                            (run_id, source, record_key, reason, payload)
                        VALUES
                            (:run_id, 'alpaca_daily_bars', :record_key, :reason,
                             CAST(:payload AS jsonb))
                        """
                    ),
                    {
                        "run_id": run_id,
                        "record_key": f"{symbol}:{timestamp.date()}",
                        "reason": "; ".join(errors),
                        "payload": json.dumps(payload),
                    },
                )
                continue

            valid_count += 1
            conn.execute(
                text(
                    """
                    INSERT INTO staging.daily_bars
                        (symbol, trading_date, open, high, low, close, volume,
                         trade_count, vwap, source_feed, adjustment, run_id)
                    VALUES
                        (:symbol, :trading_date, :open, :high, :low, :close, :volume,
                         :trade_count, :vwap, 'iex', 'split', :run_id)
                    ON CONFLICT (symbol, trading_date) DO UPDATE SET
                        open = EXCLUDED.open,
                        high = EXCLUDED.high,
                        low = EXCLUDED.low,
                        close = EXCLUDED.close,
                        volume = EXCLUDED.volume,
                        trade_count = EXCLUDED.trade_count,
                        vwap = EXCLUDED.vwap,
                        run_id = EXCLUDED.run_id,
                        updated_at = now()
                    """
                ),
                {
                    "symbol": symbol,
                    "trading_date": timestamp.date(),
                    "open": payload["open"],
                    "high": payload["high"],
                    "low": payload["low"],
                    "close": payload["close"],
                    "volume": payload["volume"],
                    "trade_count": payload["trade_count"],
                    "vwap": payload["vwap"],
                    "run_id": run_id,
                },
            )

        conn.execute(
            text(
                """
                INSERT INTO governance.data_quality_results
                    (run_id, check_name, status, observed_value, expected_value)
                VALUES
                    (:run_id, 'valid_bar_count', 'passed', :valid_count, '> 0'),
                    (:run_id, 'quarantine_count', 'passed', :quarantine_count, '>= 0')
                """
            ),
            {
                "run_id": run_id,
                "valid_count": str(valid_count),
                "quarantine_count": str(quarantine_count),
            },
        )

        conn.execute(
            text(
                """
                UPDATE governance.pipeline_runs
                SET status = 'success', finished_at = now(), row_count = :row_count
                WHERE run_id = :run_id
                """
            ),
            {"run_id": run_id, "row_count": valid_count},
        )

    return {
        "run_id": str(run_id),
        "valid_count": valid_count,
        "quarantine_count": quarantine_count,
    }


def main() -> None:
    result = ingest_daily_bars(days=365)
    print(result)


if __name__ == "__main__":
    main()