# Demo Script

## 30-second explanation

Governed Portfolio Intelligence is a paper-portfolio decision-support system.
It ingests Alpaca free-plan daily bars into PostgreSQL with raw lineage,
validation, quarantine, and reconciliation. It calculates portfolio risk and
systemic stress deterministically in Python. A custom governed retrieval
engine searches internal policy, thesis, governance, data-contract, and
runbook documents using BM25, TF-IDF, reciprocal rank fusion, reranking, and
evidence-sufficiency checks. The system produces a cited memo, requires human
approval before any action, logs the decision, and schedules outcome reviews.

## Demo flow

1. Show README problem, architecture, safety boundaries, and limitations.
2. Run quality checks and governance scorecard.
3. Show risk table, normalized price paths, beta, volatility, drawdown.
4. Show systemic stress lab and explain linear approximation limits.
5. Run approved evidence query in dashboard.
6. Show cited memo, prompt-injection flags, citation check, evidence sufficiency.
7. Show decision log pending human review and dry-run proposal.
8. Show benchmark: BM25, TF-IDF, hybrid, long-context context-size tradeoff.
9. Show AI governance scorecard and embedding model registry.
10. Close with limitations: IEX-only volume, split-adjusted closes, small corpus,
    small internal golden set, paper trading only, local Ollama memo with deterministic fallback.

## Screenshot checklist

- Dashboard Risk tab with normalized price paths
- Stress Lab tab
- Governance tab
- Retrieval tab with approved evidence query
- Memo tab with guardrail checks
- Terminal benchmark output
- Terminal AI governance output