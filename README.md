# Governed Portfolio Intelligence

A learning-first, governance-first paper-portfolio system built with Alpaca's free data plan, Python, and PostgreSQL.

The goal is not automated trading. The goal is a trustworthy decision-support system that can answer:

- What data did we use, where did it come from, and can we trace it?
- What risks does the portfolio carry?
- What evidence supports or challenges each holding thesis?
- What action is proposed, who approved it, and what happened afterward?
- Can the retrieval and AI layer prove that its evidence was permitted, current, and cited?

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