import pytest

from governed_portfolio.semantic_embeddings import SentenceTransformerEmbedder


def fake_encoder(texts):
    return [[1.0] + [0.0] * 383 for _ in texts]


def test_semantic_embedder_metadata_and_dimension():
    embedder = SentenceTransformerEmbedder(encoder=fake_encoder)
    vector = embedder.embed("human approval")
    assert embedder.model.dimension == 384
    assert len(vector) == 384
    assert embedder.model.model_name == "sentence-transformers/all-MiniLM-L6-v2"


def test_semantic_embedder_rejects_wrong_dimension():
    embedder = SentenceTransformerEmbedder(encoder=lambda texts: [[1.0, 0.0]])
    with pytest.raises(ValueError, match="Expected 384 dimensions"):
        embedder.embed("bad vector")