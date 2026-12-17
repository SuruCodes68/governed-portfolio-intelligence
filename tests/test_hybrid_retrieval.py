from governed_portfolio.hybrid_retrieval import (
    HybridRetriever,
    TfidfVectorIndex,
    reciprocal_rank_fusion,
)
from governed_portfolio.retrieval import Chunk


def sample_chunks():
    return [
        Chunk("a::0", "a", "Approval", "human approval before paper order"),
        Chunk("b::0", "b", "Energy", "oil energy shock commodity"),
        Chunk("c::0", "c", "Credit", "bank credit contagion liquidity stress"),
    ]


def test_tfidf_vector_search():
    results = TfidfVectorIndex(sample_chunks()).search("credit contagion")
    assert results[0][0].chunk_id == "c::0"


def test_reciprocal_rank_fusion_rewards_consensus():
    chunks = sample_chunks()
    ranking_one = [(chunks[0], 10.0), (chunks[1], 5.0)]
    ranking_two = [(chunks[1], 0.9), (chunks[0], 0.8)]
    fused = reciprocal_rank_fusion([ranking_one, ranking_two], top_k=2)
    assert {chunk.chunk_id for chunk, _ in fused} == {"a::0", "b::0"}


def test_hybrid_retriever_finds_approval():
    results = HybridRetriever(sample_chunks()).search("who approves paper order")
    assert results[0][0].chunk_id == "a::0"