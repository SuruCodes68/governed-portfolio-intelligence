from sqlalchemy import create_engine, text

from governed_portfolio.config import Settings
from governed_portfolio.hybrid_retrieval import HybridRetriever, evaluate_retriever
from governed_portfolio.llm_adapter import (
    deterministic_fallback_memo,
    pack_context,
    unsupported_claims,
)
from governed_portfolio.memo import build_evidence_pack, build_risk_memo, detect_prompt_injection
from governed_portfolio.rerank import evidence_sufficiency
from governed_portfolio.retrieval import load_corpus


def ai_governance_report() -> dict:
    settings = Settings.from_env()
    engine = create_engine(settings.database_url)
    with engine.connect() as connection:
        documents = connection.execute(
            text("SELECT COUNT(*) FROM governance.documents WHERE status = 'current'")
        ).scalar_one()
        chunks = connection.execute(
            text("SELECT COUNT(*) FROM governance.document_chunks WHERE status = 'current'")
        ).scalar_one()
        incomplete_chunks = connection.execute(
            text(
                """
                SELECT COUNT(*)
                FROM governance.document_chunks
                WHERE classification = ''
                   OR permitted_use = '[]'::jsonb
                   OR content_hash = ''
                """
            )
        ).scalar_one()
        pending_decisions = connection.execute(
            text(
                """
                SELECT COUNT(*)
                FROM governance.decision_log
                WHERE status = 'pending_human_review'
                """
            )
        ).scalar_one()
        roles = connection.execute(
            text(
                """
                SELECT COUNT(*)
                FROM pg_roles
                WHERE rolname IN ('portfolio_writer', 'portfolio_reader')
                """
            )
        ).scalar_one()

    retriever = HybridRetriever(load_corpus())
    evaluation = evaluate_retriever(retriever, top_k=3)
    query = "AI concentration high beta NVDA QQQ human approval systemic risk"
    evidence = build_evidence_pack(query, top_k=4)
    sufficiency = evidence_sufficiency([(item.chunk, item.score) for item in evidence])
    memo = build_risk_memo(
        trigger="AI concentration unwind scenario review.",
        metric_summary="Target beta 0.8989; AI unwind estimate -7.30%.",
        query=query,
        recommendation="Review NVDA/QQQ concentration before any paper order.",
    )
    packed = pack_context(evidence)
    fallback = deterministic_fallback_memo(
        trigger="AI concentration unwind scenario review.",
        metric_summary="Target beta 0.8989; AI unwind estimate -7.30%.",
        query=query,
    )
    unsupported = unsupported_claims(fallback, packed.citation_ids)
    injection_flags = [
        flag
        for item in evidence
        for flag in detect_prompt_injection(item.chunk.text)
    ]

    checks = {
        "registry_documents": documents >= 8,
        "registry_chunks": chunks >= 33,
        "chunk_metadata_complete": incomplete_chunks == 0,
        "retrieval_recall_at_3": evaluation["recall_at_k"] >= 0.90,
        "retrieval_mrr": evaluation["mrr"] >= 0.90,
        "evidence_sufficiency": bool(sufficiency["sufficient"]),
        "citation_check": "Citation check: passed" in memo,
        "prompt_injection_flags_none": len(injection_flags) == 0,
        "unsupported_claims_none": len(unsupported) == 0,
        "pending_human_review_exists": pending_decisions >= 1,
        "least_privilege_roles_exist": roles == 2,
    }
    score = round(100 * sum(checks.values()) / len(checks), 2)
    return {
        "score": score,
        "checks": checks,
        "documents": documents,
        "chunks": chunks,
        "incomplete_chunks": incomplete_chunks,
        "pending_decisions": pending_decisions,
        "roles": roles,
        "evaluation": evaluation,
        "sufficiency": sufficiency,
        "unsupported_claims": unsupported,
        "injection_flags": injection_flags,
    }


def main() -> None:
    report = ai_governance_report()
    print(f"AI governance score: {report['score']}/100")
    for name, passed in report["checks"].items():
        print(f"{'PASS' if passed else 'FAIL'} {name}")
    print(f"Documents: {report['documents']}")
    print(f"Chunks: {report['chunks']}")
    print(f"Pending decisions: {report['pending_decisions']}")
    print(f"Evaluation: {report['evaluation']}")


if __name__ == "__main__":
    main()