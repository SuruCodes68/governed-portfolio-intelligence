# Architecture

## Purpose
Governed Portfolio Intelligence is a paper-portfolio decision-support system. It combines Alpaca free-plan market/account data, PostgreSQL governance controls, portfolio risk analytics, systemic stress scenarios, a custom governed retrieval engine, cited memos, and human approval before any paper order.

## Pipeline
Alpaca API -> raw payloads with run ID and content hash -> validation and quarantine -> staging daily bars -> risk analytics and stress lab -> governed hybrid retrieval -> cited memo -> decision log -> human approve/reject/modify -> paper order only after explicit approval -> reconciliation and outcome review.

## Data Layers
- raw: immutable Alpaca payloads for lineage and replay.
- staging: typed daily bars, account snapshots, position snapshots, order snapshots.
- analytics: risk summaries and scenario outputs derived from staging.
- governance: pipeline runs, data quality results, quarantine, data catalog, scorecard runs, exceptions, documents, chunks, decision log.

## Retrieval Engine
The project implements its own governed retrieval core:
- heading-aware chunking
- document/chunk registry with classification, permitted use, status, version, and content hash
- BM25 inverted index
- TF-IDF cosine vector search
- reciprocal rank fusion
- governance filtering before ranking
- golden-question evaluation with Recall@k and MRR
- citation verification and prompt-injection flags

## Safety Boundaries
- Paper trading only.
- Secrets stay in local gitignored .env.
- Dry-run proposals by default.
- Deterministic Python/SQL calculates numbers and proposed trades.
- LLM output, when added, must cite governed evidence and cannot submit orders.
- Human approval is required before any paper order.
- No margin, options, or unattended trading in the core project.

## Known Limitations
- Alpaca Basic free plan uses IEX feed, not full consolidated SIP volume.
- Daily closes are split-adjusted, not dividend-adjusted.
- Stress scenarios are linear approximations, not predictions.
- Retrieval evaluation currently uses a small internal corpus and golden-question set.
- SEC filings are intentionally out of scope for this version; governed evidence is internal policy documentation.