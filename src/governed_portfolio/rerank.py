from governed_portfolio.retrieval import Chunk, tokenize


def jaccard_similarity(left: Chunk, right: Chunk) -> float:
    left_tokens = set(tokenize(left.text))
    right_tokens = set(tokenize(right.text))
    if not left_tokens or not right_tokens:
        return 0.0
    return len(left_tokens & right_tokens) / len(left_tokens | right_tokens)


def mmr_rerank(
    candidates: list[tuple[Chunk, float]],
    top_k: int = 3,
    lambda_weight: float = 0.7,
) -> list[tuple[Chunk, float]]:
    if not candidates:
        return []

    max_score = max(score for _, score in candidates) or 1.0
    remaining = [(chunk, score / max_score) for chunk, score in candidates]
    selected: list[tuple[Chunk, float]] = []

    while remaining and len(selected) < top_k:
        best_item = None
        best_value = -1.0
        for chunk, relevance in remaining:
            diversity_penalty = 0.0
            if selected:
                diversity_penalty = max(
                    jaccard_similarity(chunk, chosen) for chosen, _ in selected
                )
            value = lambda_weight * relevance - (1 - lambda_weight) * diversity_penalty
            if value > best_value:
                best_value = value
                best_item = (chunk, relevance)
        selected.append(best_item)
        remaining.remove(best_item)

    return selected


def evidence_sufficiency(
    evidence: list[tuple[Chunk, float]],
    required_documents: set[str] | None = None,
    min_items: int = 2,
) -> dict:
    required = required_documents or {"investment_policy", "systemic_risk_playbook"}
    found_documents = {chunk.document_id for chunk, _ in evidence}
    missing = sorted(required - found_documents)
    enough_items = len(evidence) >= min_items
    return {
        "sufficient": enough_items and not missing,
        "evidence_count": len(evidence),
        "found_documents": sorted(found_documents),
        "missing_documents": missing,
        "reason": (
            "Evidence covers required documents."
            if enough_items and not missing
            else "Insufficient evidence; retrieve more or ask human to review."
        ),
    }

def coverage_aware_rerank(
    candidates: list[tuple[Chunk, float]],
    top_k: int = 4,
    required_documents: set[str] | None = None,
) -> list[tuple[Chunk, float]]:
    required = required_documents or {"investment_policy", "systemic_risk_playbook"}
    selected = mmr_rerank(candidates, top_k=top_k)
    selected_ids = {chunk.chunk_id for chunk, _ in selected}
    found_documents = {chunk.document_id for chunk, _ in selected}

    for document_id in sorted(required - found_documents):
        for chunk, score in candidates:
            if chunk.document_id == document_id and chunk.chunk_id not in selected_ids:
                selected.append((chunk, score))
                selected_ids.add(chunk.chunk_id)
                break

    return selected