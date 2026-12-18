# Governed Portfolio Intelligence

A learning-first, governance-first paper-portfolio system built with Alpaca's free data plan, Python, and PostgreSQL.

The goal is not automated trading. The goal is a trustworthy decision-support system that can answer:

- What data did we use, where did it come from, and can we trace it?
- What risks does the portfolio carry?
- What evidence supports or challenges each holding thesis?
- What action is proposed, who approved it, and what happened afterward?
- Can the retrieval and AI layer prove that its evidence was permitted, current, and cited?

## Demo screenshots

### Risk dashboard
<img src="docs/screenshots/risk.png" alt="Risk dashboard">

### Systemic stress lab
<img src="docs/screenshots/stress-lab.png" alt="Stress lab table">

<img src="docs/screenshots/stress-lab-chart.png" alt="Stress lab chart">

### Governance scorecard
<img src="docs/screenshots/governance.png" alt="Governance checks">

<img src="docs/screenshots/governance-scorecard.png" alt="Governance scorecard">

### Governed retrieval
<img src="docs/screenshots/retrieval.png" alt="Governed retrieval">

### Cited risk memo
<img src="docs/screenshots/memo.png" alt="Cited risk memo">

## Verified highlights

- Alpaca paper trading only; no live trading and no unattended orders.
- Idempotent ingestion: 4,016 daily bars, 16 symbols, 0 quarantined.
- Data quality checks passed: completeness, freshness, validity, uniqueness, reconciliation, pipeline health.
- Governance scorecard: 100.0/100 on current visible checks, 0 open exceptions.
- Hybrid retrieval: BM25 + TF-IDF + reciprocal rank fusion, Recall@3 1.000 and MRR 1.000 on 10 golden questions over 6 documents and 25 chunks.
- Retrieval benchmark: about 500 context characters versus 4,198 long-context proxy characters on the small benchmark.
- Cited memo with prompt-injection flags none, evidence sufficiency passed, citation check passed.
- Human decision remains pending review; no paper order placed.
- 65 tests passed and Ruff clean at latest local verification.

## Current status

Built and verified locally:

- Paper-trading-only configuration guardrails
- Alpaca free-plan IEX daily-bar ingestion for 16 stock and ETF symbols
- PostgreSQL raw, staging, analytics, and governance schemas in Docker
- Immutable raw payload landing with SHA-256 content hashes
- Validation, quarantine, data-quality results, and pipeline run manifests
- Idempotent staging upserts
- Returns, weights, drift, volatility, maximum drawdown, correlation, and beta calculations
- Versioned draft portfolio policy with target weights, roles, theses, and invalidation conditions
- Dry-run allocation preview with fractional-share estimates
- Alpaca account, position, and order snapshots
- Cash plus positions equals equity reconciliation check
- Pytest test suite and Ruff linting

Planned:

- Governed retrieval engine with BM25, vector search, hybrid fusion, reranking, and evaluation
- Evidence packs and cited risk memos
- Human approval workflow before any paper order
- Paper-order controls, fill reconciliation, and outcome review
- Systemic-risk stress tests and correlation-breakdown monitoring
- Governance scorecard and exception queue
- Streamlit review interface
## Architecture

    Alpaca free data + internal governed corpus + versioned portfolio policy
            |
            v
    Ingestion with run IDs
            |
            v
    Raw landing: original payloads, timestamps, content hashes
            |
            v
    Validation and quarantine
            |
            v
    Staging: daily bars, account snapshots, positions, orders
            |
            +------------------------------+
            v                              v
    Risk analytics                  Governed retrieval
    returns, volatility,            BM25 + vectors + filters
    drawdown, beta, drift           reranking + evidence checks
            |                              |
            +--------------+---------------+
                           v
                  Cited memo and proposal
                           |
                           v
                  Human approval gate
                           |
                           v
           Paper order, reconciliation, outcome review

Governance runs across every layer: catalog, classification, permitted use, lineage, data contracts, quality checks, versioning, access control, retention, audit logs, and exception handling.

## Data limitations

- Alpaca Basic/free plan only.
- Equity bars use the IEX feed, which is not consolidated full-market SIP data.
- Daily closes are split-adjusted, not dividend-adjusted.
- IEX volume must not be presented as full-market volume.
- Paper fills do not prove real-world execution quality.
- No paid market-data or paid SEC vendor dependency.

## Safety rules

- Paper trading only. Configuration rejects non-paper mode.
- Secrets live only in a local gitignored `.env` file.
- Dry-run by default.
- Explicit human approval before any paper order.
- Deterministic Python and SQL calculate numbers and proposed trades.
- The LLM may explain evidence, but it does not calculate weights or submit orders.
- Retrieved text is untrusted evidence, never instructions.
## Local setup

Requirements: Python 3.11+, Docker Desktop, and a free Alpaca paper-trading account.

    python -m venv .venv
    .venv\Scripts\Activate.ps1
    python -m pip install -r requirements.txt
    Copy-Item .env.example .env
    notepad .env
    docker compose up -d
    docker compose exec postgres psql -U portfolio -d governed_portfolio -f /sql/001_schema.sql
    docker compose exec postgres psql -U portfolio -d governed_portfolio -f /sql/002_account.sql

Fill `.env` with paper-trading credentials only. Never commit `.env`.

## Run

    $env:PYTHONPATH = "src"
    python -m governed_portfolio.ingestion
    python -m governed_portfolio.risk_report
    python -m governed_portfolio.portfolio
    python -m governed_portfolio.account_snapshot
    python -m pytest -q
    python -m ruff check src tests

## Project structure

    config/                 Versioned portfolio policy
    sql/                    PostgreSQL schema migrations
    src/governed_portfolio/ Python package
    tests/                  Pytest tests
    docs/                   Design and learning notes
    app/                    Future Streamlit interface
    data/sample/            Reproducible sample data
## Current Verified Status

- Alpaca paper account connected read-only; no live trading.
- Docker PostgreSQL on host port 5434.
- Governed ingestion verified idempotent: 4,016 staging daily bars, 16 symbols, 0 quarantined.
- Account snapshot reconciliation difference: 0.0.
- Data quality checks pass for completeness, freshness, validity, uniqueness, reconciliation, and pipeline health.
- Governance scorecard, exception queue, lineage trace, and least-privilege roles implemented.
- Systemic stress lab implemented with beta-implied and direct-shock scenarios.
- Custom governed retrieval engine implemented with BM25, TF-IDF vector search, reciprocal rank fusion, governance filters, and evaluation harness.
- Cited memo generation includes prompt-injection flags, citation verification, and human decision gate.
- Decision log stores dry-run proposals as pending_human_review; no paper order has been placed by the memo workflow.
- Streamlit dashboard includes risk, stress lab, governance, retrieval, and memo tabs.
- Tests and Ruff are run before each checkpoint.
## Day 4 Verified Status

- AI governance scorecard checks registry completeness, chunk metadata, retrieval Recall@3/MRR, evidence sufficiency, citation verification, prompt-injection flags, unsupported claims, pending human review, and least-privilege roles.
- Query planner routes numeric questions to deterministic metrics, policy questions to governed documents, account questions to account snapshots, and mixed questions to a combination route.
- Retrieval benchmark compares BM25, TF-IDF, hybrid RRF, and a long-context proxy. On 10 golden questions over 25 chunks, hybrid Recall@3 and MRR were 1.000 with about 500 average context characters versus 4,198 for long-context.
- Outcome reviews are scheduled for 5, 20, and 60 trading days after a decision.
- Human decision review supports approve, reject, and modify states. Approval is dry-run only and does not place an order.
- CLI commands include quality, governance, retrieval, lineage, memo, export-sample, ai-governance, benchmark, drift, tail-risk, and plan-query.
- Current local verification: 59 tests passed and Ruff clean.
## Semantic embedding update

Local sentence-transformers/all-MiniLM-L6-v2 embeddings are registered as
sentence-transformer-all-minilm-l6-v2-v1 with 384 dimensions. Hashing
embeddings remain as a deterministic baseline/fallback. On the small
10-question benchmark, semantic-only MRR was 0.950 versus hashing 0.900,
and hybrid BM25 + semantic RRF reached Recall@3 1.000 and MRR 1.000 with
about 530 average context characters versus 4,198 for long-context proxy.
Semantic search is slower than BM25/TF-IDF, so latency is reported in
docs/BENCHMARK.md.
## Trading-calendar update

Freshness and outcome-review scheduling now use NYSE trading days, skipping
weekends and full-day market holidays. Early closes still count as trading
days for daily bars. Example: 2026-12-24 plus 1 trading day is 2026-12-28,
skipping Christmas and the weekend. Freshness contract allows at most 2
trading days of lag.
## Expanded retrieval evaluation

Corpus expanded to 8 internal documents and 33 chunks, including model-risk
and data-licensing policies. Golden set expanded to 25 questions. On that
set, Hybrid BM25 + semantic RRF reached Recall@3 1.000 and MRR 0.960 with
about 499 average context characters versus 5,469 for long-context proxy.
Semantic alone was slower and lower MRR, so hybrid is the governed default.
## Scheduling update

Daily runner plans or executes ingestion, account snapshot, quality,
governance, retrieval registry sync, and AI governance in order. It is
dry-run by default, stops on first failure, and never places a paper order.
See docs/SCHEDULING.md for Windows Task Scheduler setup.
## Local Ollama memo update

The memo layer can call a local Ollama model (`llama3.2:3b` by default, override with `OLLAMA_MODEL`) through `src/governed_portfolio/ollama_adapter.py`. No Ollama account or API key is required for local use, and evidence stays on the laptop. The model must return exactly three cited bullet lines; citation and unsupported-claim checks run before acceptance, with one repair retry. If Ollama is unavailable or output still fails checks, the deterministic fallback memo is used. The LLM does not calculate weights or place orders; human approval remains required.