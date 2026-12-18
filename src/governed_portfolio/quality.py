from dataclasses import dataclass
from datetime import date
from pathlib import Path

import yaml
from sqlalchemy import text

from governed_portfolio.config import Settings
from governed_portfolio.ingestion import make_engine
from governed_portfolio.trading_calendar import (
    latest_expected_trading_day,
    trading_days_between,
)


@dataclass(frozen=True)
class QualityCheck:
    name: str
    status: str
    observed: str
    expected: str


def load_contract(path: str = "config/data_contract.yaml") -> dict:
    return yaml.safe_load(Path(path).read_text(encoding="utf-8"))


def evaluate_symbol_counts(
    counts: dict[str, int], expected_symbols: list[str], minimum_rows: int
) -> QualityCheck:
    missing = [symbol for symbol in expected_symbols if counts.get(symbol, 0) == 0]
    too_few = [
        symbol
        for symbol in expected_symbols
        if 0 < counts.get(symbol, 0) < minimum_rows
    ]
    passed = not missing and not too_few
    return QualityCheck(
        name="symbol_completeness",
        status="passed" if passed else "failed",
        observed=f"missing={missing}, too_few={too_few}, counts={counts}",
        expected=f"all {len(expected_symbols)} symbols present with >= {minimum_rows} rows",
    )


def run_quality_checks() -> list[QualityCheck]:
    contract = load_contract()
    settings = Settings.from_env()
    engine = make_engine(settings)
    checks: list[QualityCheck] = []

    with engine.connect() as conn:
        counts = {
            row.symbol: int(row.row_count)
            for row in conn.execute(
                text(
                    """
                    SELECT symbol, count(*) AS row_count
                    FROM staging.daily_bars
                    GROUP BY symbol
                    ORDER BY symbol
                    """
                )
            )
        }
        checks.append(
            evaluate_symbol_counts(
                counts,
                contract["expected_symbols"],
                int(contract["minimum_rows_per_symbol"]),
            )
        )

        latest = conn.execute(
            text("SELECT max(trading_date) AS latest_date FROM staging.daily_bars")
        ).scalar_one()
        expected_latest = latest_expected_trading_day(date.today())
        lag_days = trading_days_between(latest, expected_latest)
        checks.append(
            QualityCheck(
                name="freshness",
                status="passed"
                if lag_days <= int(contract.get("max_latest_trading_day_lag", contract.get("max_latest_date_lag_days", 2)))
                else "failed",
                observed=f"latest={latest}, expected_latest={expected_latest}, trading_day_lag={lag_days}",
                expected=f"lag <= {contract.get('max_latest_trading_day_lag', 2)} trading days",
            )
        )

        invalid = conn.execute(
            text(
                """
                SELECT count(*) FROM staging.daily_bars
                WHERE open <= 0 OR high <= 0 OR low <= 0 OR close <= 0
                   OR high < low OR volume < 0
                """
            )
        ).scalar_one()
        checks.append(
            QualityCheck(
                name="validity",
                status="passed" if invalid == 0 else "failed",
                observed=f"invalid_rows={invalid}",
                expected="invalid_rows=0",
            )
        )

        duplicates = conn.execute(
            text(
                """
                SELECT count(*) FROM (
                    SELECT symbol, trading_date, count(*) AS n
                    FROM staging.daily_bars
                    GROUP BY symbol, trading_date
                    HAVING count(*) > 1
                ) d
                """
            )
        ).scalar_one()
        checks.append(
            QualityCheck(
                name="uniqueness",
                status="passed" if duplicates == 0 else "failed",
                observed=f"duplicate_keys={duplicates}",
                expected="duplicate_keys=0",
            )
        )

        raw_count = conn.execute(
            text("SELECT count(*) FROM raw.alpaca_daily_bars")
        ).scalar_one()
        staging_count = conn.execute(
            text("SELECT count(*) FROM staging.daily_bars")
        ).scalar_one()
        quarantine_count = conn.execute(
            text("SELECT count(*) FROM governance.quarantine_records")
        ).scalar_one()
        checks.append(
            QualityCheck(
                name="raw_to_staging_reconciliation",
                status="passed"
                if raw_count >= staging_count and quarantine_count == 0
                else "review",
                observed=(
                    f"raw={raw_count}, staging={staging_count}, "
                    f"quarantine={quarantine_count}"
                ),
                expected="raw >= staging and quarantine explained",
            )
        )

        failed_runs = conn.execute(
            text(
                """
                SELECT count(*) FROM governance.pipeline_runs
                WHERE status NOT IN ('success', 'running')
                """
            )
        ).scalar_one()
        checks.append(
            QualityCheck(
                name="pipeline_run_health",
                status="passed" if failed_runs == 0 else "failed",
                observed=f"failed_runs={failed_runs}",
                expected="failed_runs=0",
            )
        )

    return checks


def main() -> None:
    for check in run_quality_checks():
        print(f"{check.status.upper():6} {check.name}: {check.observed} | expected {check.expected}")


if __name__ == "__main__":
    main()