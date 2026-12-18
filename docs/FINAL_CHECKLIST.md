# Final Packaging Checklist

## Verified locally

- Alpaca paper account read-only connection
- Docker PostgreSQL on host port 5434
- Idempotent ingestion: 4,016 staging bars, 16 symbols, 0 quarantined
- Data quality checks passed
- Governance catalog, scorecard, exception queue
- Systemic stress lab
- Governed BM25 + TF-IDF hybrid retrieval
- Coverage-aware reranking and evidence sufficiency
- Cited memo with prompt-injection and citation guardrails
- Decision log pending human review, dry-run only, no order placed
- AI governance scorecard
- Query planner/router
- Retrieval benchmark versus long-context proxy
- Outcome reviews scheduled at 5, 20, and 60 trading days
- Human decision review function
- Hashing embedding registry, 25 embeddings, idempotent sync
- Reliability drills: retry/backoff, schema drift, quarantine failure drill
- Dashboard tabs: Risk, Stress Lab, Governance, Retrieval, Memo
- 80 tests passed and Ruff clean at latest checkpoint

## Before GitHub push

- Save dashboard screenshots in docs/screenshots
- Review README first screen
- Confirm .env ignored and .env.example placeholders only
- Confirm no raw licensed market data redistribution
- Confirm sample aggregates only in data/sample
- Run pytest and Ruff
- Review git status and staged files
- Commit only with explicit approval
- Push only with explicit approval

## Honest limitations

- Alpaca free plan IEX volume is not full-market volume
- Closes are split-adjusted, not dividend-adjusted
- Stress scenarios are linear approximations, not predictions
- Corpus and golden set are small
- Hashing embeddings are weaker than semantic embeddings
- Local Ollama LLM verified; deterministic fallback remains required
- Paper trading does not prove real execution quality
## Semantic embeddings verified

- Local all-MiniLM-L6-v2, 384 dimensions, no API key.
- Registry: 25 semantic embeddings, idempotent sync.
- Benchmark includes hashing, semantic, and BM25 + semantic hybrid.
- Hashing kept as baseline/fallback.
## Local Ollama verified

- Ollama runs locally with llama3.2:3b; no account/API key required.
- Adapter enforces cited three-bullet output, one repair retry, deterministic fallback.
- Live memo accepted with Source: ollama and fallback reason None.
- LLM does not calculate weights or place orders.