from governed_portfolio.governance import remediation_for, score_checks
from governed_portfolio.quality import QualityCheck


def test_score_checks_full_marks():
    checks = [
        QualityCheck("symbol_completeness", "passed", "ok", "ok"),
        QualityCheck("freshness", "passed", "ok", "ok"),
        QualityCheck("validity", "passed", "ok", "ok"),
        QualityCheck("uniqueness", "passed", "ok", "ok"),
        QualityCheck("raw_to_staging_reconciliation", "passed", "ok", "ok"),
        QualityCheck("pipeline_run_health", "passed", "ok", "ok"),
    ]
    score, components = score_checks(checks)
    assert score == 100
    assert len(components) == 6


def test_score_checks_failed_freshness_loses_points():
    checks = [QualityCheck("freshness", "failed", "lag=9", "lag<=4")]
    score, _ = score_checks(checks)
    assert score == 0


def test_remediation_is_specific():
    assert "Backfill" in remediation_for("symbol_completeness")