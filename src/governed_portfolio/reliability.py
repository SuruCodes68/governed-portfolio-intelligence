import time
from collections.abc import Callable
from typing import TypeVar

T = TypeVar("T")

EXPECTED_BAR_COLUMNS = {
    "symbol",
    "trading_date",
    "open",
    "high",
    "low",
    "close",
    "volume",
}


def retry_with_backoff(
    operation: Callable[[], T],
    max_attempts: int = 3,
    base_delay_seconds: float = 0.1,
    sleep: Callable[[float], None] = time.sleep,
) -> T:
    last_error: Exception | None = None
    for attempt in range(1, max_attempts + 1):
        try:
            return operation()
        except Exception as error:  # noqa: BLE001 - retry boundary records final failure
            last_error = error
            if attempt == max_attempts:
                break
            sleep(base_delay_seconds * (2 ** (attempt - 1)))
    raise RuntimeError(f"Operation failed after {max_attempts} attempts") from last_error


def detect_schema_drift(columns: set[str]) -> dict:
    missing = sorted(EXPECTED_BAR_COLUMNS - columns)
    extra = sorted(columns - EXPECTED_BAR_COLUMNS)
    return {
        "drift_detected": bool(missing or extra),
        "missing_columns": missing,
        "extra_columns": extra,
    }


def validate_bar_record(record: dict) -> list[str]:
    errors = []
    for field in ["symbol", "trading_date", "open", "high", "low", "close", "volume"]:
        if field not in record or record[field] is None:
            errors.append(f"missing_{field}")
    if errors:
        return errors
    if record["open"] <= 0 or record["high"] <= 0:
        errors.append("non_positive_price")
    if record["low"] <= 0 or record["close"] <= 0:
        errors.append("non_positive_price")
    if record["high"] < record["low"]:
        errors.append("high_below_low")
    if record["volume"] < 0:
        errors.append("negative_volume")
    return sorted(set(errors))


def failure_drill() -> dict:
    records = [
        {
            "symbol": "SPY",
            "trading_date": "2026-12-15",
            "open": 690,
            "high": 695,
            "low": 685,
            "close": 688.52,
            "volume": 1000,
        },
        {
            "symbol": "AAPL",
            "trading_date": "2026-12-15",
            "open": 330,
            "high": 320,
            "low": 335,
            "close": 327.665,
            "volume": -5,
        },
        {"symbol": "NVDA", "trading_date": "2026-12-15"},
    ]
    valid = []
    quarantined = []
    for record in records:
        errors = validate_bar_record(record)
        if errors:
            quarantined.append({"symbol": record.get("symbol"), "errors": errors})
        else:
            valid.append(record["symbol"])
    return {"valid": valid, "quarantined": quarantined}


def main() -> None:
    print(detect_schema_drift(EXPECTED_BAR_COLUMNS))
    print(detect_schema_drift({"symbol", "close", "unexpected_field"}))
    print(failure_drill())


if __name__ == "__main__":
    main()