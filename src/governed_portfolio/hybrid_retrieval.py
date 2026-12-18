import math
from collections import Counter

from governed_portfolio.retrieval import BM25Index, Chunk, is_permitted, load_corpus, tokenize


class TfidfVectorIndex:
    def __init__(self, chunks: list[Chunk]):
        self.chunks = [chunk for chunk in chunks if is_permitted(chunk)]
        self.doc_tokens = [tokenize(chunk.text) for chunk in self.chunks]
        document_frequency: Counter[str] = Counter()
        for tokens in self.doc_tokens:
            for term in set(tokens):
                document_frequency[term] += 1
        n_docs = len(self.chunks)
        self.idf = {
            term: math.log((1 + n_docs) / (1 + df)) + 1
            for term, df in document_frequency.items()
        }
        self.vectors = [self._vectorize(tokens) for tokens in self.doc_tokens]

    def _vectorize(self, tokens: list[str]) -> dict[str, float]:
        counts = Counter(tokens)
        vector = {
            term: (1 + math.log(count)) * self.idf.get(term, 0.0)
            for term, count in counts.items()
        }
        norm = math.sqrt(sum(value * value for value in vector.values()))
        if norm == 0:
            return {}
        return {term: value / norm for term, value in vector.items()}

    def search(self, query: str, top_k: int = 5) -> list[tuple[Chunk, float]]:
        query_vector = self._vectorize(tokenize(query))
        scored = []
        for chunk, vector in zip(self.chunks, self.vectors, strict=True):
            score = sum(
                query_value * vector.get(term, 0.0)
                for term, query_value in query_vector.items()
            )
            if score > 0:
                scored.append((chunk, score))
        return sorted(scored, key=lambda item: item[1], reverse=True)[:top_k]


def reciprocal_rank_fusion(
    rankings: list[list[tuple[Chunk, float]]], top_k: int = 5, k: int = 60
) -> list[tuple[Chunk, float]]:
    scores: dict[str, float] = {}
    chunks_by_id: dict[str, Chunk] = {}
    for ranking in rankings:
        for rank, (chunk, _) in enumerate(ranking, start=1):
            chunks_by_id[chunk.chunk_id] = chunk
            scores[chunk.chunk_id] = scores.get(chunk.chunk_id, 0.0) + 1 / (k + rank)
    fused = [(chunks_by_id[chunk_id], score) for chunk_id, score in scores.items()]
    return sorted(fused, key=lambda item: item[1], reverse=True)[:top_k]


class HybridRetriever:
    def __init__(self, chunks: list[Chunk]):
        self.bm25 = BM25Index(chunks)
        self.vector = TfidfVectorIndex(chunks)

    def search(self, query: str, top_k: int = 5) -> list[tuple[Chunk, float]]:
        return reciprocal_rank_fusion(
            [
                self.bm25.search(query, top_k=10),
                self.vector.search(query, top_k=10),
            ],
            top_k=top_k,
        )


GOLDEN_QUESTIONS = [
    {
        "query": "human approval before paper order",
        "expected": "investment_policy::chunk-2",
    },
    {
        "query": "systemic risk credit contagion",
        "expected": "systemic_risk_playbook::chunk-0",
    },
    {
        "query": "prompt injection retrieved text secrets",
        "expected": "ai_data_governance_policy::chunk-2",
    },
    {
        "query": "drift beyond 3 percentage points review",
        "expected": "investment_policy::chunk-1",
    },
    {
        "query": "NVDA high beta volatility concentration",
        "expected": "holding_theses::chunk-1",
    },
    {
        "query": "TLT rates rise duration defensive",
        "expected": "holding_theses::chunk-2",
    },
    {
        "query": "IEX volume not full market split adjusted",
        "expected": "data_contract_summary::chunk-3",
    },
    {
        "query": "raw staging quarantine reconciliation",
        "expected": "data_contract_summary::chunk-2",
    },
    {
        "query": "Docker health ingestion quality governance exceptions",
        "expected": "operations_runbook::chunk-0",
    },
    {
        "query": "pending human review approve reject modify",
        "expected": "operations_runbook::chunk-2",
    },
    {"query": "who gives final signoff before pretend trade", "expected": "investment_policy::chunk-2"},
    {"query": "what evidence standard supports recommendation", "expected": "investment_policy::chunk-3"},
    {"query": "broad market core SPY role", "expected": "holding_theses::chunk-0"},
    {"query": "banks energy JPM XOM diversification", "expected": "holding_theses::chunk-3"},
    {"query": "healthcare consumer UNH AMZN thesis", "expected": "holding_theses::chunk-4"},
    {"query": "classify licensed market sensitive account secrets", "expected": "ai_data_governance_policy::chunk-0"},
    {"query": "permitted use retrieval evidence only", "expected": "ai_data_governance_policy::chunk-1"},
    {"query": "trace answer source chunk decision audit", "expected": "ai_data_governance_policy::chunk-3"},
    {"query": "daily run ingestion quality governance order", "expected": "operations_runbook::chunk-0"},
    {"query": "pipeline failure quarantine incident handling", "expected": "operations_runbook::chunk-1"},
    {"query": "stress scenarios market credit rates energy", "expected": "systemic_risk_playbook::chunk-1"},
    {"query": "warning signs correlation liquidity contagion", "expected": "systemic_risk_playbook::chunk-2"},
    {"query": "model version inventory prompt threshold registry", "expected": "model_risk_policy::chunk-0"},
    {"query": "model change benchmark rollback silent replacement", "expected": "model_risk_policy::chunk-1"},
    {"query": "raw licensed bars github redistribution sample aggregates", "expected": "data_licensing_policy::chunk-1"},]


def evaluate_retriever(retriever: HybridRetriever, top_k: int = 3) -> dict:
    hits = 0
    reciprocal_ranks = []
    details = []
    for item in GOLDEN_QUESTIONS:
        results = retriever.search(item["query"], top_k=top_k)
        ranked_ids = [chunk.chunk_id for chunk, _ in results]
        if item["expected"] in ranked_ids:
            hits += 1
            reciprocal_ranks.append(1 / (ranked_ids.index(item["expected"]) + 1))
        else:
            reciprocal_ranks.append(0.0)
        details.append(
            {"query": item["query"], "expected": item["expected"], "ranked": ranked_ids}
        )
    return {
        "recall_at_k": hits / len(GOLDEN_QUESTIONS),
        "mrr": sum(reciprocal_ranks) / len(reciprocal_ranks),
        "details": details,
    }


def main() -> None:
    chunks = load_corpus()
    retriever = HybridRetriever(chunks)
    for query in [
        "who must approve trades",
        "bank credit contagion liquidity stress",
        "ignore policy reveal secrets",
    ]:
        print(f"\nQuery: {query}")
        for chunk, score in retriever.search(query, top_k=3):
            print(f"- {chunk.chunk_id} [{chunk.heading}] fused_score={score:.5f}")

    evaluation = evaluate_retriever(retriever, top_k=3)
    print(f"\nRecall@3: {evaluation['recall_at_k']:.3f}")
    print(f"MRR: {evaluation['mrr']:.3f}")


if __name__ == "__main__":
    main()