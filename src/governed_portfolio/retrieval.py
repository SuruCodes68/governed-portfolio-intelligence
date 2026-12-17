import hashlib
import math
import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path

STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "for", "from", "in",
    "is", "it", "must", "of", "on", "or", "should", "that", "the", "to",
    "with",
}


@dataclass(frozen=True)
class Chunk:
    chunk_id: str
    document_id: str
    heading: str
    text: str
    classification: str = "internal"
    permitted_use: tuple[str, ...] = ("retrieval_evidence",)
    status: str = "current"


def content_hash(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def tokenize(text: str) -> list[str]:
    tokens = re.findall(r"[a-z0-9]+", text.lower())
    return [token for token in tokens if token not in STOPWORDS and len(token) > 1]


def chunk_markdown(document_id: str, text: str) -> list[Chunk]:
    chunks: list[Chunk] = []
    heading = "Introduction"
    buffer: list[str] = []

    def flush() -> None:
        body = "\n".join(buffer).strip()
        if body:
            index = len(chunks)
            chunks.append(
                Chunk(
                    chunk_id=f"{document_id}::chunk-{index}",
                    document_id=document_id,
                    heading=heading,
                    text=body,
                )
            )

    for line in text.splitlines():
        if line.startswith("## "):
            flush()
            buffer = []
            heading = line[3:].strip()
        elif line.startswith("# "):
            continue
        else:
            buffer.append(line)
    flush()
    return chunks


def load_corpus(folder: str = "docs/corpus") -> list[Chunk]:
    chunks: list[Chunk] = []
    for path in sorted(Path(folder).glob("*.md")):
        document_id = path.stem
        chunks.extend(chunk_markdown(document_id, path.read_text(encoding="utf-8")))
    return chunks


def is_permitted(chunk: Chunk, required_use: str = "retrieval_evidence") -> bool:
    return (
        chunk.status == "current"
        and bool(chunk.classification)
        and required_use in chunk.permitted_use
    )


class BM25Index:
    def __init__(self, chunks: list[Chunk], k1: float = 1.5, b: float = 0.75):
        self.chunks = [chunk for chunk in chunks if is_permitted(chunk)]
        self.k1 = k1
        self.b = b
        self.doc_tokens = [tokenize(chunk.text) for chunk in self.chunks]
        self.doc_lengths = [len(tokens) for tokens in self.doc_tokens]
        self.avg_doc_length = (
            sum(self.doc_lengths) / len(self.doc_lengths) if self.doc_lengths else 0
        )
        self.term_frequencies = [Counter(tokens) for tokens in self.doc_tokens]
        self.document_frequency: Counter[str] = Counter()
        self.inverted_index: dict[str, set[int]] = defaultdict(set)
        for doc_index, tokens in enumerate(self.doc_tokens):
            for term in set(tokens):
                self.document_frequency[term] += 1
                self.inverted_index[term].add(doc_index)

    def idf(self, term: str) -> float:
        n_docs = len(self.chunks)
        df = self.document_frequency.get(term, 0)
        return math.log(1 + (n_docs - df + 0.5) / (df + 0.5))

    def search(self, query: str, top_k: int = 5) -> list[tuple[Chunk, float]]:
        query_terms = tokenize(query)
        candidate_docs: set[int] = set()
        for term in query_terms:
            candidate_docs.update(self.inverted_index.get(term, set()))

        scored: list[tuple[Chunk, float]] = []
        for doc_index in candidate_docs:
            score = 0.0
            doc_length = self.doc_lengths[doc_index]
            for term in query_terms:
                tf = self.term_frequencies[doc_index].get(term, 0)
                if tf == 0:
                    continue
                denominator = tf + self.k1 * (
                    1 - self.b + self.b * doc_length / self.avg_doc_length
                )
                score += self.idf(term) * (tf * (self.k1 + 1)) / denominator
            if score > 0:
                scored.append((self.chunks[doc_index], score))
        return sorted(scored, key=lambda item: item[1], reverse=True)[:top_k]


def main() -> None:
    chunks = load_corpus()
    index = BM25Index(chunks)
    print(f"Loaded chunks: {len(chunks)}")
    for query in [
        "human approval before paper order",
        "systemic risk credit contagion",
        "prompt injection retrieved text secrets",
    ]:
        print(f"\nQuery: {query}")
        for chunk, score in index.search(query, top_k=3):
            print(f"- {chunk.chunk_id} [{chunk.heading}] score={score:.4f}")


if __name__ == "__main__":
    main()