import hashlib
import math
from dataclasses import dataclass

from governed_portfolio.retrieval import Chunk, is_permitted, load_corpus, tokenize


@dataclass(frozen=True)
class EmbeddingModel:
    model_id: str = "hashing-embedding-v1"
    provider: str = "local"
    model_name: str = "hashing_embedding"
    model_version: str = "v1"
    dimension: int = 128


class HashingEmbedder:
    def __init__(self, model: EmbeddingModel | None = None):
        self.model = model or EmbeddingModel()

    def embed(self, text: str) -> list[float]:
        vector = [0.0] * self.model.dimension
        for token in tokenize(text):
            digest = hashlib.sha256(token.encode("utf-8")).hexdigest()
            index = int(digest[:8], 16) % self.model.dimension
            sign = 1.0 if int(digest[8:10], 16) % 2 == 0 else -1.0
            vector[index] += sign
        norm = math.sqrt(sum(value * value for value in vector))
        if norm == 0:
            return vector
        return [value / norm for value in vector]


def cosine_similarity(left: list[float], right: list[float]) -> float:
    if len(left) != len(right):
        raise ValueError("Embedding dimensions must match")
    return sum(a * b for a, b in zip(left, right, strict=True))


class EmbeddingIndex:
    def __init__(self, chunks: list[Chunk], embedder: HashingEmbedder | None = None):
        self.embedder = embedder or HashingEmbedder()
        self.chunks = [chunk for chunk in chunks if is_permitted(chunk)]
        self.vectors = {
            chunk.chunk_id: self.embedder.embed(chunk.heading + " " + chunk.text)
            for chunk in self.chunks
        }

    def search(self, query: str, top_k: int = 3) -> list[tuple[Chunk, float]]:
        query_vector = self.embedder.embed(query)
        scored = [
            (chunk, cosine_similarity(query_vector, self.vectors[chunk.chunk_id]))
            for chunk in self.chunks
        ]
        return sorted(scored, key=lambda item: item[1], reverse=True)[:top_k]


def main() -> None:
    index = EmbeddingIndex(load_corpus())
    print(f"Model: {index.embedder.model}")
    print(f"Indexed chunks: {len(index.chunks)}")
    for chunk, score in index.search("human approval before paper order"):
        print(f"{score:.4f} {chunk.chunk_id} {chunk.heading}")




def sync_embeddings() -> dict:
    from sqlalchemy import create_engine, text

    from governed_portfolio.config import Settings
    from governed_portfolio.retrieval import content_hash

    chunks = [chunk for chunk in load_corpus() if is_permitted(chunk)]
    embedder = HashingEmbedder()
    model = embedder.model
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

        for chunk in chunks:
            vector = embedder.embed(chunk.heading + " " + chunk.text)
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
                    "content_hash": content_hash(chunk.text),
                },
            )

    return {"model_id": model.model_id, "chunks_embedded": len(chunks)}

if __name__ == "__main__":
    main()