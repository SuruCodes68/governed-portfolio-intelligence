from collections.abc import Callable, Iterable

from governed_portfolio.embeddings import EmbeddingIndex, EmbeddingModel
from governed_portfolio.retrieval import content_hash, is_permitted, load_corpus

SEMANTIC_MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"


class SentenceTransformerEmbedder:
    """Local semantic embedder with governed model metadata."""

    model = EmbeddingModel(
        model_id="sentence-transformer-all-minilm-l6-v2-v1",
        provider="sentence-transformers",
        model_name=SEMANTIC_MODEL_NAME,
        model_version="v1",
        dimension=384,
    )

    def __init__(
        self,
        model_name: str = SEMANTIC_MODEL_NAME,
        encoder: Callable[[list[str]], Iterable[Iterable[float]]] | None = None,
    ) -> None:
        self.model_name = model_name
        if encoder is None:
            from sentence_transformers import SentenceTransformer

            transformer = SentenceTransformer(model_name)
            encoder = lambda texts: transformer.encode(
                texts,
                normalize_embeddings=True,
                show_progress_bar=False,
            )
        self._encoder = encoder

    def embed_many(self, texts: list[str]) -> list[list[float]]:
        vectors = [[float(value) for value in vector] for vector in self._encoder(texts)]
        for vector in vectors:
            if len(vector) != self.model.dimension:
                raise ValueError(
                    f"Expected {self.model.dimension} dimensions, got {len(vector)}"
                )
        return vectors

    def embed(self, text: str) -> list[float]:
        return self.embed_many([text])[0]


def sync_semantic_embeddings(
    embedder: SentenceTransformerEmbedder | None = None,
) -> dict:
    from sqlalchemy import create_engine, text

    from governed_portfolio.config import Settings

    chunks = [chunk for chunk in load_corpus() if is_permitted(chunk)]
    embedder = embedder or SentenceTransformerEmbedder()
    model = embedder.model
    vectors = embedder.embed_many(
        [chunk.heading + " " + chunk.text for chunk in chunks]
    )
    settings = Settings.from_env()
    engine = create_engine(settings.database_url)

    with engine.begin() as connection:
        connection.execute(
            text(
                """
                INSERT INTO governance.embedding_models (
                    model_id, provider, model_name, model_version, dimension, status
                )
                VALUES (:model_id, :provider, :model_name, :model_version, :dimension, 'active')
                ON CONFLICT (model_id) DO UPDATE
                SET provider = EXCLUDED.provider,
                    model_name = EXCLUDED.model_name,
                    model_version = EXCLUDED.model_version,
                    dimension = EXCLUDED.dimension,
                    status = 'active'
                """
            ),
            {
                "model_id": model.model_id,
                "provider": model.provider,
                "model_name": model.model_name,
                "model_version": model.model_version,
                "dimension": model.dimension,
            },
        )
        for chunk, vector in zip(chunks, vectors, strict=True):
            connection.execute(
                text(
                    """
                    INSERT INTO governance.chunk_embeddings (
                        chunk_id, model_id, vector, content_hash
                    )
                    VALUES (:chunk_id, :model_id, :vector, :content_hash)
                    ON CONFLICT (chunk_id, model_id) DO UPDATE
                    SET vector = EXCLUDED.vector,
                        content_hash = EXCLUDED.content_hash,
                        created_at = now()
                    """
                ),
                {
                    "chunk_id": chunk.chunk_id,
                    "model_id": model.model_id,
                    "vector": vector,
                    "content_hash": content_hash(chunk.heading + " " + chunk.text),
                },
            )
    return {"model_id": model.model_id, "chunks_embedded": len(chunks)}


def main() -> None:
    embedder = SentenceTransformerEmbedder()
    index = EmbeddingIndex(load_corpus(), embedder=embedder)
    query = "human approval before paper order"
    print("Model:", embedder.model)
    print("Query:", query)
    for chunk, score in index.search(query, top_k=3):
        print(f"{score:.4f} {chunk.chunk_id} {chunk.heading}")


if __name__ == "__main__":
    main()