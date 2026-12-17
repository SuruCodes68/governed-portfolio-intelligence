from governed_portfolio.ai_governance import ai_governance_report


def test_ai_governance_report_structure():
    report = ai_governance_report()
    assert 0 <= report["score"] <= 100
    assert "evidence_sufficiency" in report["checks"]
    assert "unsupported_claims_none" in report["checks"]