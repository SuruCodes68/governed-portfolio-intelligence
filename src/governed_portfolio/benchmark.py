import time
from pathlib import Path

from governed_portfolio.embeddings import EmbeddingIndex
from governed_portfolio.hybrid_retrieval import (
    HybridRetriever,
    TfidfVectorIndex,
    evaluate_retriever,
    reciprocal_rank_fusion,
)
from governed_portfolio.retrieval import BM25Index, load_corpus


class IndexRetriever:
    def __init__(self, index):
        self.index = index

    def search(self, query: str, top_k: int = 3):
        return self.index.search(query, top_k=top_k)


class FusionRetriever:
    def __init__(self, indexes):
        self.indexes = indexes

    def search(self, query: str, top_k: int = 3):
        rankings = [index.search(query, top_k=10) for index in self.indexes]
        return reciprocal_rank_fusion(rankings)[:top_k]


def benchmark_retriever(name: str, retriever, chunks) -> dict:
    start = time.perf_counter()
    evaluation = evaluate_retriever(retriever, top_k=3)
    elapsed_ms = (time.perf_counter() - start) * 1000
    context_chars = 0
    for detail in evaluation["details"]:
        for chunk_id in detail["ranked"]:
            chunk = next(item for item in chunks if item.chunk_id == chunk_id)
            context_chars += len(chunk.text)
    return {
        "method": name,
        "recall_at_3": evaluation["recall_at_k"],
        "mrr": evaluation["mrr"],
        "avg_latency_ms": elapsed_ms / max(len(evaluation["details"]), 1),
        "avg_context_chars": context_chars / max(len(evaluation["details"]), 1),
    }


def run_benchmark(include_semantic: bool = False) -> list[dict]:
    chunks = load_corpus()
    methods = [
        ("BM25 only", IndexRetriever(BM25Index(chunks))),
        ("TF-IDF only", IndexRetriever(TfidfVectorIndex(chunks))),
        ("Hashing embedding only", IndexRetriever(EmbeddingIndex(chunks))),
        ("Hybrid RRF", HybridRetriever(chunks)),
    ]
    if include_semantic:
        from governed_portfolio.semantic_embeddings import SentenceTransformerEmbedder

        semantic_index = EmbeddingIndex(
            chunks,
            embedder=SentenceTransformerEmbedder(),
        )
        methods.extend(
            [
                ("Semantic embedding only", IndexRetriever(semantic_index)),
                (
                    "Hybrid BM25 + semantic RRF",
                    FusionRetriever([BM25Index(chunks), semantic_index]),
                ),
            ]
        )
    results = [benchmark_retriever(name, retriever, chunks) for name, retriever in methods]
    results.append(
        {
            "method": "Long-context proxy",
            "recall_at_3": 1.0,
            "mrr": 1.0,
            "avg_latency_ms": 0.0,
            "avg_context_chars": sum(len(chunk.text) for chunk in chunks),
        }
    )
    return results


def write_benchmark_report(path: str = "docs/BENCHMARK.md") -> list[dict]:
    results = run_benchmark(include_semantic=True)
    lines = [
        "# Retrieval Benchmark",
        "",
        "Golden set: 25 questions over 8 internal documents and 33 chunks.",
        "This is a small harness-proof benchmark, not proof retrieval is solved.",
        "",
        "| Method | Recall@3 | MRR | Avg latency ms | Avg context chars |",
        "|---|---:|---:|---:|---:|",
    ]
    for result in results:
        lines.append(
            "| {method} | {recall:.3f} | {mrr:.3f} | {latency:.3f} | {chars:.0f} |".format(
                method=result["method"],
                recall=result["recall_at_3"],
                mrr=result["mrr"],
                latency=result["avg_latency_ms"],
                chars=result["avg_context_chars"],
            )
        )
    lines.extend(
        [
            "",
            "Interpretation:",
            "- Semantic embeddings should improve meaning-based matching over hashing.",
            "- Long-context has perfect recall by construction but sends every chunk.",
            "- Governed retrieval reduces context size and enforces permitted-use filters.",
            "- Expand golden questions before making production claims.",
            "",
        ]
    )
    Path(path).write_text("\n".join(lines), encoding="utf-8")
    return results


def main() -> None:
    results = write_benchmark_report()
    for result in results:
        print(result)
    print("Wrote docs/BENCHMARK.md")


if __name__ == "__main__":
    main()