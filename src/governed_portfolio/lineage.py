from sqlalchemy import text

from governed_portfolio.config import Settings
from governed_portfolio.ingestion import make_engine

LINEAGE_PATH = (
    "Alpaca API -> raw.alpaca_daily_bars -> validation/quarantine -> "
    "staging.daily_bars -> risk analytics -> governance scorecard -> "
    "evidence memo -> decision_log"
)


def trace_symbol(symbol: str = "NVDA") -> dict:
    settings = Settings.from_env()
    engine = make_engine(settings)
    with engine.connect() as conn:
        staging = conn.execute(
            text(
                """
                SELECT symbol, trading_date, close, source_feed, adjustment, run_id
                FROM staging.daily_bars
                WHERE symbol = :symbol
                ORDER BY trading_date DESC
                LIMIT 1
                """
            ),
            {"symbol": symbol},
        ).mappings().first()

        raw = conn.execute(
            text(
                """
                SELECT symbol, bar_timestamp, content_hash, run_id, ingested_at
                FROM raw.alpaca_daily_bars
                WHERE symbol = :symbol
                ORDER BY bar_timestamp DESC
                LIMIT 1
                """
            ),
            {"symbol": symbol},
        ).mappings().first()

        run = None
        if staging is not None:
            run = conn.execute(
                text(
                    """
                    SELECT run_id, source, status, row_count, started_at, finished_at
                    FROM governance.pipeline_runs
                    WHERE run_id = :run_id
                    """
                ),
                {"run_id": staging["run_id"]},
            ).mappings().first()

        quality = conn.execute(
            text(
                """
                SELECT check_name, status, observed_value, expected_value
                FROM governance.data_quality_results
                ORDER BY created_at DESC
                LIMIT 5
                """
            )
        ).mappings().all()

        decision = conn.execute(
            text(
                """
                SELECT decision_id, status, evidence_query, memo_hash, created_at
                FROM governance.decision_log
                ORDER BY created_at DESC
                LIMIT 1
                """
            )
        ).mappings().first()

    return {
        "symbol": symbol,
        "source": "Alpaca Basic free plan, IEX feed, split-adjusted daily bars",
        "raw": dict(raw) if raw else None,
        "staging": dict(staging) if staging else None,
        "pipeline_run": dict(run) if run else None,
        "recent_quality_checks": [dict(row) for row in quality],
        "latest_decision": dict(decision) if decision else None,
        "lineage_path": LINEAGE_PATH,
    }


def main() -> None:
    trace = trace_symbol("NVDA")
    for key, value in trace.items():
        print(f"{key}: {value}")


if __name__ == "__main__":
    main()