import json
import uuid

from alpaca.trading.client import TradingClient
from alpaca.trading.enums import QueryOrderStatus
from alpaca.trading.requests import GetOrdersRequest
from sqlalchemy import text

from governed_portfolio.config import Settings
from governed_portfolio.ingestion import make_engine


def reconciliation_difference(cash: float, positions_value: float, equity: float) -> float:
    return (cash + positions_value) - equity


def to_float(value) -> float | None:
    if value is None:
        return None
    return float(value)


def capture_account_snapshot() -> dict:
    settings = Settings.from_env()
    engine = make_engine(settings)
    client = TradingClient(
        settings.alpaca_api_key,
        settings.alpaca_api_secret,
        paper=settings.alpaca_paper,
    )

    account = client.get_account()
    positions = client.get_all_positions()
    orders = client.get_orders(
        GetOrdersRequest(status=QueryOrderStatus.ALL, limit=100)
    )

    run_id = uuid.uuid4()
    snapshot_id = uuid.uuid4()
    cash = float(account.cash)
    equity = float(account.equity)
    positions_value = sum(float(p.market_value or 0) for p in positions)
    difference = reconciliation_difference(cash, positions_value, equity)
    reconciled = abs(difference) <= 0.01

    with engine.begin() as conn:
        conn.execute(
            text(
                """
                INSERT INTO governance.pipeline_runs
                    (run_id, source, status, row_count, metadata)
                VALUES
                    (:run_id, 'alpaca_account_snapshot', 'running', :row_count,
                     CAST(:metadata AS jsonb))
                """
            ),
            {
                "run_id": run_id,
                "row_count": len(positions),
                "metadata": json.dumps({"paper": True}),
            },
        )

        conn.execute(
            text(
                """
                INSERT INTO staging.account_snapshots
                    (snapshot_id, run_id, status, currency, cash, equity,
                     buying_power, portfolio_value)
                VALUES
                    (:snapshot_id, :run_id, :status, :currency, :cash, :equity,
                     :buying_power, :portfolio_value)
                """
            ),
            {
                "snapshot_id": snapshot_id,
                "run_id": run_id,
                "status": str(account.status),
                "currency": account.currency,
                "cash": cash,
                "equity": equity,
                "buying_power": float(account.buying_power),
                "portfolio_value": equity,
            },
        )

        for position in positions:
            conn.execute(
                text(
                    """
                    INSERT INTO staging.position_snapshots
                        (snapshot_id, symbol, qty, avg_entry_price, current_price,
                         market_value, unrealized_pl)
                    VALUES
                        (:snapshot_id, :symbol, :qty, :avg_entry_price, :current_price,
                         :market_value, :unrealized_pl)
                    """
                ),
                {
                    "snapshot_id": snapshot_id,
                    "symbol": position.symbol,
                    "qty": float(position.qty),
                    "avg_entry_price": to_float(position.avg_entry_price),
                    "current_price": to_float(position.current_price),
                    "market_value": to_float(position.market_value),
                    "unrealized_pl": to_float(position.unrealized_pl),
                },
            )

        for order in orders:
            conn.execute(
                text(
                    """
                    INSERT INTO staging.order_snapshots
                        (order_id, run_id, symbol, side, qty, filled_qty,
                         filled_avg_price, status, submitted_at, filled_at)
                    VALUES
                        (:order_id, :run_id, :symbol, :side, :qty, :filled_qty,
                         :filled_avg_price, :status, :submitted_at, :filled_at)
                    ON CONFLICT (order_id) DO UPDATE SET
                        filled_qty = EXCLUDED.filled_qty,
                        filled_avg_price = EXCLUDED.filled_avg_price,
                        status = EXCLUDED.status,
                        filled_at = EXCLUDED.filled_at,
                        updated_at = now()
                    """
                ),
                {
                    "order_id": str(order.id),
                    "run_id": run_id,
                    "symbol": order.symbol,
                    "side": str(order.side),
                    "qty": to_float(order.qty),
                    "filled_qty": to_float(order.filled_qty),
                    "filled_avg_price": to_float(order.filled_avg_price),
                    "status": str(order.status),
                    "submitted_at": order.submitted_at,
                    "filled_at": order.filled_at,
                },
            )

        conn.execute(
            text(
                """
                INSERT INTO governance.data_quality_results
                    (run_id, check_name, status, observed_value, expected_value)
                VALUES
                    (:run_id, 'cash_plus_positions_equals_equity', :status,
                     :observed_value, 'abs difference <= 0.01')
                """
            ),
            {
                "run_id": run_id,
                "status": "passed" if reconciled else "failed",
                "observed_value": str(round(difference, 6)),
            },
        )

        conn.execute(
            text(
                """
                UPDATE governance.pipeline_runs
                SET status = 'success', finished_at = now()
                WHERE run_id = :run_id
                """
            ),
            {"run_id": run_id},
        )

    return {
        "run_id": str(run_id),
        "snapshot_id": str(snapshot_id),
        "cash": cash,
        "equity": equity,
        "positions": len(positions),
        "positions_value": positions_value,
        "orders_seen": len(orders),
        "reconciliation_difference": difference,
        "reconciled": reconciled,
    }


def main() -> None:
    print(capture_account_snapshot())


if __name__ == "__main__":
    main()