# Interview Guide

## Why not generic RAG?

Naive RAG embeds everything, retrieves top chunks, and generates without
governance or evaluation. This project filters by classification, permitted
use, status, and version before ranking; combines BM25 and TF-IDF with RRF;
reranks for diversity and required-document coverage; verifies citations;
checks evidence sufficiency; and benchmarks against BM25, TF-IDF, and
long-context baselines.

## Why deterministic code for numbers?

LLMs can explain evidence, but portfolio weights, beta, VaR, stress loss, and
order proposals must be reproducible. Python and SQL own calculations and
actions. The LLM layer is constrained to cited explanation.

## How is data governance enforced?

Data contracts define owner, steward, source, feed, adjustment, classification,
permitted use, and prohibited use. Quality checks cover completeness,
freshness, validity, uniqueness, reconciliation, and run health. Failed checks
create exceptions with severity, owner, evidence, and remediation. Lineage
traces source to raw payload, staging bar, quality checks, memo, and decision.

## How is AI governance enforced?

The retrieval registry stores document and chunk metadata, hashes, status,
classification, and permitted use. Embedding models are versioned. AI
governance checks registry completeness, metadata completeness, Recall@3, MRR,
evidence sufficiency, citation verification, prompt-injection flags,
unsupported claims, pending human review, and least-privilege roles.

## What are the limitations?

Alpaca free plan provides IEX-only real-time coverage and delayed historical
full-market context, so volume is not full-market volume. Closes are
split-adjusted, not dividend-adjusted. Stress tests are linear approximations.
The corpus and golden set are small. Hashing embeddings prove adapter and
registry design but are weaker than semantic embeddings. Paper trading does not
prove real execution quality.

## What would you build next?

Replace hashing embeddings with a local sentence-transformer behind the same
adapter, expand golden questions, add trading-calendar-aware freshness, add
outcome review completion, add scheduling, and only then consider paper-order
submission behind explicit approval and pre-trade checks.
## Semantic embeddings interview explanation

Problem: hashing embeddings match exact tokens, so approval wording can rank
below unrelated governance text. Solution: local all-MiniLM-L6-v2 semantic
embeddings behind the same adapter, with model/version/dimension stored in
the governance registry. Hashing remains baseline/fallback. Evaluation:
on 25 golden questions, semantic-only MRR 0.913 versus hashing 0.920;
BM25 + semantic hybrid Recall@3 1.000 and MRR 0.960. Limitation: small corpus,
higher latency, and model download/cache must be governed like any dependency.
## Trading calendar interview explanation

Business days are not enough for market data because exchanges close on
holidays. I added a trading-calendar module with NYSE full-day closures,
used it for freshness lag and 5/20/60-day outcome reviews, and tested
Christmas/New Year boundaries. Limitation: holiday list must be maintained
or replaced by an exchange calendar feed in production.
## Local Ollama interview explanation

I used a small local Ollama model instead of a frontier cloud model because the LLM job is narrow: write a cited memo from governed evidence while deterministic code owns numbers and actions. The adapter sends packed evidence to localhost, enforces a three-bullet citation contract, verifies citations and unsupported claims, allows one repair retry, and falls back to a deterministic memo if checks fail. Limitation: a 3B local model is weaker than frontier models, so governance checks and human approval are essential.