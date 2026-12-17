import pytest

from governed_portfolio.embeddings import (
    EmbeddingIndex,
    HashingEmbedder,
    cosine_similarity,
)
from governed_portfolio.retrieval import Chunk


def test_hashing_embedding_is_normalized():
    vector = HashingEmbedder().embed("human approval paper order")
    assert len(vector) == 128
    assert cosine_similarity(vector, vector) == pytest.approx(1.0)


def test_embedding_index_blocks_superseded_chunk():
    chunks = [
        Chunk(
            chunk_id="doc::chunk-0",
            document_id="doc",
            heading="Approval",
            text="Human approval required before paper order.",
        ),
        Chunk(
            chunk_id="doc::chunk-1",
            document_id="doc",
            heading="Old Approval",
            text="Human approval required before paper order.",
            status="superseded",
        ),
    ]
    results = EmbeddingIndex(chunks).search("human approval paper order")
    assert [chunk.chunk_id for chunk, _score in results] == ["doc::chunk-0"]