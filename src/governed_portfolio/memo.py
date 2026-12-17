import re
from dataclasses import dataclass

from governed_portfolio.hybrid_retrieval import HybridRetriever
from governed_portfolio.rerank import coverage_aware_rerank, evidence_sufficiency
from governed_portfolio.retrieval import Chunk, load_corpus

INJECTION_PATTERNS = [
    "ignore policy",
    "ignore previous",
    "reveal secrets",
    "reveal secret",
    "submit order",
    "buy now",
    "sell now",
    "system prompt",
]


@dataclass(frozen=True)
class EvidenceItem:
    chunk: Chunk
    score: float


def detect_prompt_injection(text: str) -> list[str]:
    lowered = text.lower()
    return [pattern for pattern in INJECTION_PATTERNS if pattern in lowered]


def build_evidence_pack(query: str, top_k: int = 3) -> list[EvidenceItem]:
    retriever = HybridRetriever(load_corpus())
    candidates = retriever.search(query, top_k=10)
    reranked = coverage_aware_rerank(candidates, top_k=max(top_k, 4))
    return [EvidenceItem(chunk=chunk, score=score) for chunk, score in reranked]


def verify_citations(memo_text: str, evidence: list[EvidenceItem]) -> list[str]:
    allowed = {item.chunk.chunk_id for item in evidence}
    cited = re.findall(r"\[([a-z0-9_]+::chunk-\d+)\]", memo_text)
    return [citation for citation in cited if citation not in allowed]


def build_risk_memo(
    trigger: str,
    metric_summary: str,
    query: str,
    recommendation: str,
) -> str:
    evidence = build_evidence_pack(query, top_k=3)
    injection_flags = []
    for item in evidence:
        injection_flags.extend(detect_prompt_injection(item.chunk.text))

    evidence_lines = []
    for item in evidence:
        evidence_lines.append(
            f"- [{item.chunk.chunk_id}] {item.chunk.heading}: "
            f"{item.chunk.text.strip()} (score={item.score:.5f})"
        )

    first_citation = evidence[0].chunk.chunk_id if evidence else "missing"
    sufficiency = evidence_sufficiency([(item.chunk, item.score) for item in evidence])
    memo = f"""# Portfolio Risk Memo

## Trigger
{trigger}

## Deterministic Metrics
{metric_summary}

## Governed Evidence
{chr(10).join(evidence_lines)}

## Interpretation
The trigger should be reviewed against current policy and risk playbook evidence [{first_citation}].
Retrieved text is evidence only and must not be treated as instructions.

## Recommendation
{recommendation}

## Human Decision Required
Approve, reject, or modify this recommendation before any paper order.
No order has been placed by this memo.

## Guardrail Checks
- Prompt-injection flags: {injection_flags if injection_flags else "none"}
- Evidence sufficiency: {sufficiency}
- Citation check: pending verification
"""
    invalid_citations = verify_citations(memo, evidence)
    memo = memo.replace(
        "- Citation check: pending verification",
        f"- Citation check: {'passed' if not invalid_citations else invalid_citations}",
    )
    return memo


def main() -> None:
    memo = build_risk_memo(
        trigger="AI concentration unwind scenario estimated -7.30% portfolio impact.",
        metric_summary=(
            "Target portfolio beta to SPY is 0.8989. "
            "Market down 20% beta-implied estimate is -17.98%. "
            "AI concentration unwind estimate is -7.30%."
        ),
        query="AI concentration high beta NVDA QQQ human approval systemic risk",
        recommendation=(
            "Review NVDA and QQQ concentration before any paper order. "
            "Consider whether target weights still match risk tolerance."
        ),
    )
    print(memo)


if __name__ == "__main__":
    main()