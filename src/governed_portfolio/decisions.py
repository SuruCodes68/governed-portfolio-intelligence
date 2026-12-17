import hashlib
import json
import uuid

import pandas as pd
from sqlalchemy import text

from governed_portfolio.config import Settings
from governed_portfolio.ingestion import make_engine
from governed_portfolio.memo import build_risk_memo
from governed_portfolio.portfolio import allocation_preview, load_portfolio_config
from governed_portfolio.risk_report import load_close_prices


def build_order_proposal(equity: float = 100_000.0) -> pd.DataFrame:
    config = load_portfolio_config()
    prices = load_close_prices()
    latest_prices = prices.iloc[-1]
    preview = allocation_preview(config, latest_prices, equity=equity)
    proposal = preview.copy()
    proposal["side"] = "buy"
    proposal["order_type"] = "market"
    proposal["time_in_force"] = "day"
    proposal["status"] = "dry_run_only"
    return proposal


def run_pre_trade_checks(proposal: pd.DataFrame, equity: float = 100_000.0) -> dict:
    total_value = float(proposal["target_value"].sum())
    max_weight = float(proposal["target_weight"].max())
    return {
        "paper_only": True,
        "dry_run_only": True,
        "human_approval_required": True,
        "no_margin": total_value <= equity + 0.01,
        "max_single_holding_ok": max_weight <= 0.25,
        "total_proposed_value": total_value,
        "max_target_weight": max_weight,
        "order_count": len(proposal),
    }


def create_decision_record() -> dict:
    proposal = build_order_proposal()
    checks = run_pre_trade_checks(proposal)
    evidence_query = (
        "AI concentration high beta NVDA QQQ human approval systemic risk"
    )
    memo = build_risk_memo(
        trigger="Initial dry-run allocation proposal for paper portfolio.",
        metric_summary=(
            f"Proposed value {checks['total_proposed_value']:.2f}; "
            f"max target weight {checks['max_target_weight']:.2%}; "
            f"orders {checks['order_count']}."
        ),
        query=evidence_query,
        recommendation=(
            "Review concentration, target weights, and evidence before approving "
            "any paper order."
        ),
    )
    decision_id = uuid.uuid4()
    memo_hash = hashlib.sha256(memo.encode("utf-8")).hexdigest()
    proposal_records = proposal.round(6).to_dict(orient="records")

    settings = Settings.from_env()
    engine = make_engine(settings)
    with engine.begin() as conn:
        conn.execute(
            text(
                """
                INSERT INTO governance.decision_log
                    (decision_id, trigger, evidence_query, memo_hash,
                     proposal, pre_trade_checks, status)
                VALUES
                    (:decision_id, :trigger, :evidence_query, :memo_hash,
                     CAST(:proposal AS jsonb), CAST(:checks AS jsonb),
                     'pending_human_review')
                """
            ),
            {
                "decision_id": str(decision_id),
                "trigger": "Initial dry-run allocation proposal",
                "evidence_query": evidence_query,
                "memo_hash": memo_hash,
                "proposal": json.dumps(proposal_records),
                "checks": json.dumps(checks),
            },
        )

    return {
        "decision_id": str(decision_id),
        "status": "pending_human_review",
        "checks": checks,
        "memo_hash": memo_hash,
    }


def main() -> None:
    result = create_decision_record()
    print(result)
    print("No paper order was placed.")


if __name__ == "__main__":
    main()