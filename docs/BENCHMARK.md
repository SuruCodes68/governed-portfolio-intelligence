# Retrieval Benchmark

Golden set: 25 questions over 8 internal documents and 33 chunks.
This is a small harness-proof benchmark, not proof retrieval is solved.

| Method | Recall@3 | MRR | Avg latency ms | Avg context chars |
|---|---:|---:|---:|---:|
| BM25 only | 1.000 | 0.960 | 0.028 | 476 |
| TF-IDF only | 1.000 | 0.933 | 0.053 | 481 |
| Hashing embedding only | 0.960 | 0.920 | 0.331 | 489 |
| Hybrid RRF | 1.000 | 0.940 | 0.080 | 476 |
| Semantic embedding only | 1.000 | 0.913 | 12.060 | 500 |
| Hybrid BM25 + semantic RRF | 1.000 | 0.960 | 13.950 | 499 |
| Long-context proxy | 1.000 | 1.000 | 0.000 | 5469 |

Interpretation:
- Semantic embeddings should improve meaning-based matching over hashing.
- Long-context has perfect recall by construction but sends every chunk.
- Governed retrieval reduces context size and enforces permitted-use filters.
- Expand golden questions before making production claims.
