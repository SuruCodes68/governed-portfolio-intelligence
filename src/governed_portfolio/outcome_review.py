import uuid
from datetime import date, timedelta

import pandas as pd
from sqlalchemy import create_engine, text

from governed_portfolio.config import Settings


def add_business_days(start: date, days: int) -> date:
    current = start
    added = 0
    while added < days:
        current += timedelta(days=1)
        if current.weekday() < 5:
            added += 1
    return current


def schedule_outcome_reviews(decision_id: str, decision_date: date) -> list[dict]:
    settings = Settings.from_env()
    engine = create_engine(settings.database_url)
    rows = []
    with engine.begin() as connection:
        for horizon in [5, 20, 60]:
            scheduled_for = add_business_days(decision_date, horizon)
            review_id = str(uuid.uuid4())
            connection.execute(
                text(
                    """
                    INSERT INTO governance.outcome_reviews (
                        review_id, decision_id, horizon_trading_days, scheduled_for
                    )
                    VALUES (:review_id, :decision_id, :horizon, :scheduled_for)
                    ON CONFLICT (decision_id, horizon_trading_days) DO NOTHING
                    """
                ),
                {
                    "review_id": review_id,
                    "decision_id": decision_id,
                    "horizon": horizon,
                    "scheduled_for": scheduled_for,
                },
            )
            rows.append(
                {
                    "horizon_trading_days": horizon,
                    "scheduled_for": scheduled_for.isoformat(),
                }
            )
    return rows


def evaluate_outcome(
    portfolio_prices: pd.Series,
    benchmark_prices: pd.Series,
) -> dict:
    portfolio_return = float(portfolio_prices.iloc[-1] / portfolio_prices.iloc[0] - 1)
    benchmark_return = float(benchmark_prices.iloc[-1] / benchmark_prices.iloc[0] - 1)
    running_peak = portfolio_prices.cummax()
    max_drawdown = float((portfolio_prices / running_peak - 1).min())
    return {
        "portfolio_return": portfolio_return,
        "benchmark_return": benchmark_return,
        "excess_return": portfolio_return - benchmark_return,
        "max_drawdown": max_drawdown,
    }


def main() -> None:
    settings = Settings.from_env()
    engine = create_engine(settings.database_url)
    with engine.connect() as connection:
        decision = connection.execute(
            text(
                """
                SELECT decision_id, created_at::date AS decision_date
                FROM governance.decision_log
                ORDER BY created_at DESC
                LIMIT 1
                """
            )
        ).mappings().one()
    rows = schedule_outcome_reviews(
        str(decision["decision_id"]),
        decision["decision_date"],
    )
    print(f"Decision: {decision['decision_id']}")
    print(rows)


if __name__ == "__main__":
    main()