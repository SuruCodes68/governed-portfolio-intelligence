# Retrieval Benchmark

Golden set: 10 questions over 6 internal documents and 25 chunks.
This is a small harness-proof benchmark, not proof retrieval is solved.

| Method | Recall@3 | MRR | Avg latency ms | Avg context chars |
|---|---:|---:|---:|---:|
| BM25 only | 1.000 | 1.000 | 0.026 | 500 |
| TF-IDF only | 1.000 | 0.933 | 0.041 | 510 |
| Hybrid RRF | 1.000 | 1.000 | 0.074 | 500 |
| Long-context proxy | 1.000 | 1.000 | 0.000 | 4198 |

Interpretation:
- Hybrid retrieval should match or beat single-method retrieval.
- Long-context has perfect recall by construction but sends every chunk.
- Governed retrieval reduces context size and enforces permitted-use filters.
- Expand golden questions before making production claims.
