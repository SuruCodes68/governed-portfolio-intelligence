import json
import uuid

from sqlalchemy import text

from governed_portfolio.config import Settings
from governed_portfolio.ingestion import make_engine
from governed_portfolio.quality import QualityCheck, load_contract, run_quality_checks

WEIGHTS = {
    "symbol_completeness": 20,
    "freshness": 20,
    "validity": 20,
    "uniqueness": 15,
    "raw_to_staging_reconciliation": 15,
    "pipeline_run_health": 10,
}


def score_checks(checks: list[QualityCheck]) -> tuple[float, list[dict]]:
    components = []
    total = 0.0
    for check in checks:
        weight = WEIGHTS.get(check.name, 0)
        earned = weight if check.status == "passed" else weight / 2 if check.status == "review" else 0
        total += earned
        components.append(
            {
                "check": check.name,
                "status": check.status,
                "weight": weight,
                "earned": earned,
                "observed": check.observed,
                "expected": check.expected,
            }
        )
    return total, components


def remediation_for(check_name: str) -> str:
    actions = {
        "symbol_completeness": "Backfill missing symbols and rerun ingestion.",
        "freshness": "Check Alpaca availability, market calendar, and ingestion schedule.",
        "validity": "Inspect quarantined records and fix source mapping or validation rules.",
        "uniqueness": "Investigate duplicate keys and enforce idempotent upserts.",
        "raw_to_staging_reconciliation": "Reconcile raw, staging, and quarantine counts by run.",
        "pipeline_run_health": "Inspect failed pipeline runs and replay safely after fixing cause.",
    }
    return actions.get(check_name, "Investigate and document remediation.")


def build_governance_scorecard() -> dict:
    contract = load_contract()
    checks = run_quality_checks()
    score, components = score_checks(checks)
    settings = Settings.from_env()
    engine = make_engine(settings)
    scorecard_id = uuid.uuid4()
    exceptions = []

    with engine.begin() as conn:
        conn.execute(
            text(
                """
                INSERT INTO governance.data_assets
                    (asset_id, name, owner, steward, source, classification,
                     permitted_use, not_permitted, lineage)
                VALUES
                    (:asset_id, :name, :owner, :steward, :source, :classification,
                     CAST(:permitted_use AS jsonb), CAST(:not_permitted AS jsonb),
                     CAST(:lineage AS jsonb))
                ON CONFLICT (asset_id) DO UPDATE SET
                    owner = EXCLUDED.owner,
                    steward = EXCLUDED.steward,
                    source = EXCLUDED.source,
                    classification = EXCLUDED.classification,
                    permitted_use = EXCLUDED.permitted_use,
                    not_permitted = EXCLUDED.not_permitted,
                    lineage = EXCLUDED.lineage,
                    updated_at = now()
                """
            ),
            {
                "asset_id": contract["dataset"],
                "name": "Alpaca daily bars",
                "owner": contract["owner"],
                "steward": contract["steward"],
                "source": contract["source"],
                "classification": contract["classification"],
                "permitted_use": json.dumps(contract["permitted_use"]),
                "not_permitted": json.dumps(contract["not_permitted"]),
                "lineage": json.dumps(
                    {
                        "source": "Alpaca IEX daily bars",
                        "raw": "raw.alpaca_daily_bars",
                        "staging": "staging.daily_bars",
                        "analytics": "risk_report",
                        "governance": "quality and scorecard checks",
                    }
                ),
            },
        )

        conn.execute(
            text(
                """
                INSERT INTO governance.scorecard_runs
                    (scorecard_id, overall_score, components)
                VALUES
                    (:scorecard_id, :overall_score, CAST(:components AS jsonb))
                """
            ),
            {
                "scorecard_id": scorecard_id,
                "overall_score": score,
                "components": json.dumps(components),
            },
        )

        for check in checks:
            if check.status == "passed":
                continue
            exception = {
                "exception_id": str(uuid.uuid4()),
                "check_name": check.name,
                "severity": "high" if check.status == "failed" else "medium",
                "owner": contract["owner"],
                "evidence": check.observed,
                "remediation": remediation_for(check.name),
            }
            exceptions.append(exception)
            conn.execute(
                text(
                    """
                    INSERT INTO governance.exceptions
                        (exception_id, scorecard_id, check_name, severity, owner,
                         evidence, remediation)
                    VALUES
                        (:exception_id, :scorecard_id, :check_name, :severity, :owner,
                         :evidence, :remediation)
                    """
                ),
                {"scorecard_id": scorecard_id, **exception},
            )

    return {
        "scorecard_id": str(scorecard_id),
        "overall_score": score,
        "components": components,
        "exceptions": exceptions,
    }


def main() -> None:
    result = build_governance_scorecard()
    print(f"Governance score: {result['overall_score']:.1f} / 100")
    for component in result["components"]:
        print(
            f"- {component['check']}: {component['earned']:.1f}/"
            f"{component['weight']} ({component['status']})"
        )
    print(f"Open exceptions created: {len(result['exceptions'])}")


if __name__ == "__main__":
    main()