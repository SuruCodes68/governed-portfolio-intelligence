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
- Governed hybrid retrieval: BM25 + local semantic embeddings + reciprocal rank fusion, Recall@3 1.000 and MRR 0.960 on 25 golden questions over 8 internal documents and 33 chunks.
- Retrieval benchmark: about 499 average context characters versus 5,469 long-context proxy characters on the small internal benchmark.
- Cited memo with prompt-injection flags none, evidence sufficiency passed, citation check passed.
- Human decision remains pending review; no paper order placed.
- 80 tests passed and Ruff clean at latest local verification.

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
- Alpaca account, position, and order snapshots with reconciliation check
- Governed retrieval engine with BM25, TF-IDF, semantic embeddings, hybrid fusion, reranking, and evaluation
- Evidence packs, cited risk memos, and local Ollama memo adapter with deterministic fallback
- Human approval workflow before any paper order; no paper order placed
- Decision log, outcome reviews, systemic-risk stress tests, tail-risk and drift reports
- Governance scorecard, exception queue, lineage, and least-privilege database roles
- Streamlit review interface, Typer CLI, sample aggregate exports, and GitHub Actions CI
- Pytest test suite and Ruff linting

Future optional work:

- SEC filing evidence, only if a free readable extraction path is proven
- Paid consolidated SIP data for full-market volume and intraday analysis
- Orchestrator such as Airflow or Dagster if scheduling needs outgrow the local runner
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

Requirements: Python 3.13, Docker Desktop, and a free Alpaca paper-trading account. Optional: Ollama with llama3.2:3b for local cited memos; deterministic fallback works without it.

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
    python -m ruff check src tests app

streamlit run app/streamlit_app.py

## Project structure

    config/                 Versioned portfolio policy
    sql/                    PostgreSQL schema migrations
    src/governed_portfolio/ Python package
    tests/                  Pytest tests
    docs/                   Design and learning notes
    app/                    Streamlit review dashboard
    data/sample/            Reproducible sample data
## Final verified status

- Alpaca paper account only; real market prices, simulated money and execution.
- Idempotent PostgreSQL ingestion: 4,016 daily bars, 16 symbols, 251 trading days per symbol, 0 quarantined records at verification.
- Data contracts, quality checks, governance catalog, scorecard, exception queue, lineage, and least-privilege database roles.
- Risk analytics, systemic stress lab, tail-risk report, drift report, decision log, and human approve/reject/modify gate. No paper order has been placed.
- Governed retrieval over 8 internal documents and 33 chunks: BM25, TF-IDF, hashing baseline, local semantic embeddings, hybrid reciprocal-rank fusion, coverage-aware reranking, and evidence-sufficiency checks.
- Expanded benchmark on 25 golden questions: hybrid BM25 + semantic Recall@3 1.000, MRR 0.960, about 499 average context characters versus 5,469 for the long-context proxy. This is a small internal harness proof, not production retrieval proof.
- Trading-calendar-aware freshness and outcome-review dates using NYSE holidays.
- Governed daily runner is dry-run by default, stops on first failure, and never places an order. Scheduling guide is included; no Windows scheduled task is created by default.
- Local Ollama memo adapter uses llama3.2:3b by default, enforces exactly three cited bullet lines, verifies citations and unsupported claims, allows one repair retry, and falls back to a deterministic memo if checks fail.
- SEC filings are intentionally out of scope for this version. The governed corpus is internal policy evidence, not company filing evidence.
- Latest local verification: 80 tests passed, Ruff clean.

## Limitations

- Alpaca free-plan real-time data is IEX-only: prices are real, but volume is venue-specific and partial, not full-market consolidated volume.
- Daily closes are split-adjusted, not dividend-adjusted.
- Portfolio target weights are a draft policy for decision-support testing, not a final investment recommendation.
- Stress scenarios are linear approximations, not predictions.
- Retrieval benchmark uses a small internal corpus and golden-question set.
- A small local LLM is weaker than frontier cloud models, so citation checks, deterministic fallback, and human approval are required.
