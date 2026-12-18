# Retrieval Benchmark

Golden set: 10 questions over 6 internal documents and 25 chunks.
This is a small harness-proof benchmark, not proof retrieval is solved.

| Method | Recall@3 | MRR | Avg latency ms | Avg context chars |
|---|---:|---:|---:|---:|
| BM25 only | 1.000 | 1.000 | 0.028 | 500 |
| TF-IDF only | 1.000 | 0.933 | 0.044 | 510 |
| Hashing embedding only | 1.000 | 0.900 | 0.258 | 501 |
| Hybrid RRF | 1.000 | 1.000 | 0.073 | 500 |
| Semantic embedding only | 1.000 | 0.950 | 11.474 | 522 |
| Hybrid BM25 + semantic RRF | 1.000 | 1.000 | 10.623 | 530 |
| Long-context proxy | 1.000 | 1.000 | 0.000 | 4198 |

Interpretation:
- Semantic embeddings should improve meaning-based matching over hashing.
- Long-context has perfect recall by construction but sends every chunk.
- Governed retrieval reduces context size and enforces permitted-use filters.
- Expand golden questions before making production claims.
