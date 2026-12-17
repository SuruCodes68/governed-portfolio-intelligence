from sqlalchemy import create_engine, text

from governed_portfolio.config import Settings

ALLOWED_DECISIONS = {"approve", "reject", "modify"}


def validate_decision(decision: str, notes: str) -> str:
    normalized = decision.strip().lower()
    if normalized not in ALLOWED_DECISIONS:
        raise ValueError("Decision must be approve, reject, or modify")
    if normalized == "modify" and not notes.strip():
        raise ValueError("Modify decision requires notes explaining the change")
    return normalized


def latest_pending_decision() -> dict | None:
    settings = Settings.from_env()
    engine = create_engine(settings.database_url)
    with engine.connect() as connection:
        row = connection.execute(
            text(
                """
                SELECT decision_id, created_at, trigger, status
                FROM governance.decision_log
                WHERE status = 'pending_human_review'
                ORDER BY created_at DESC
                LIMIT 1
                """
            )
        ).mappings().first()
    return dict(row) if row else None


def record_human_decision(decision: str, notes: str = "") -> dict:
    normalized = validate_decision(decision, notes)
    pending = latest_pending_decision()
    if pending is None:
        raise ValueError("No pending human review decision found")

    settings = Settings.from_env()
    engine = create_engine(settings.database_url)
    status = {
        "approve": "approved_dry_run_only",
        "reject": "rejected",
        "modify": "modify_requested",
    }[normalized]

    with engine.begin() as connection:
        connection.execute(
            text(
                """
                UPDATE governance.decision_log
                SET status = :status,
                    human_decision = :decision,
                    human_notes = :notes,
                    decided_at = now()
                WHERE decision_id = :decision_id
                  AND status = 'pending_human_review'
                """
            ),
            {
                "status": status,
                "decision": normalized,
                "notes": notes,
                "decision_id": pending["decision_id"],
            },
        )

    return {
        "decision_id": str(pending["decision_id"]),
        "human_decision": normalized,
        "status": status,
        "order_placed": False,
    }


def main() -> None:
    pending = latest_pending_decision()
    print(f"Latest pending decision: {pending}")
    print("No decision recorded by this command. No order placed.")


if __name__ == "__main__":
    main()