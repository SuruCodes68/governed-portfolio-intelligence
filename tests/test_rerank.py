from governed_portfolio.rerank import evidence_sufficiency, mmr_rerank
from governed_portfolio.retrieval import Chunk


def test_mmr_prefers_diverse_evidence():
    candidates = [
        (Chunk("a::0", "investment_policy", "Risk", "NVDA QQQ concentration risk"), 10.0),
        (Chunk("a::1", "investment_policy", "Risk", "NVDA QQQ concentration risk"), 9.5),
        (
            Chunk(
                "b::0",
                "systemic_risk_playbook",
                "Stress",
                "credit contagion liquidity stress",
            ),
            8.0,
        ),
    ]
    selected = mmr_rerank(candidates, top_k=2)
    assert [chunk.chunk_id for chunk, _ in selected] == ["a::0", "b::0"]


def test_evidence_sufficiency_requires_policy_and_risk():
    evidence = [
        (Chunk("a::0", "investment_policy", "Risk", "risk limits"), 1.0),
        (Chunk("b::0", "systemic_risk_playbook", "Stress", "stress scenarios"), 0.9),
    ]
    result = evidence_sufficiency(evidence)
    assert result["sufficient"] is True
    assert result["missing_documents"] == []


def test_evidence_sufficiency_flags_missing_document():
    evidence = [(Chunk("a::0", "investment_policy", "Risk", "risk limits"), 1.0)]
    result = evidence_sufficiency(evidence)
    assert result["sufficient"] is False
    assert result["missing_documents"] == ["systemic_risk_playbook"]

def test_coverage_aware_rerank_adds_required_document():
    from governed_portfolio.rerank import coverage_aware_rerank

    candidates = [
        (Chunk("h::1", "holding_theses", "Growth", "NVDA QQQ concentration"), 10.0),
        (Chunk("s::0", "systemic_risk_playbook", "Stress", "credit contagion"), 9.0),
        (Chunk("s::3", "systemic_risk_playbook", "Response", "human approval"), 8.0),
        (Chunk("i::1", "investment_policy", "Risk", "drift review limits"), 7.0),
    ]
    selected = coverage_aware_rerank(candidates, top_k=3)
    documents = {chunk.document_id for chunk, _ in selected}
    assert "investment_policy" in documents
    assert "systemic_risk_playbook" in documents