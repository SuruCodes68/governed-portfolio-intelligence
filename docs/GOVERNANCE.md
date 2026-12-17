# AI Data Governance

## Governance Question
Can we trust this data, where did it come from, who may use it, and can we reproduce this decision later?

## Controls
- Data contract for Alpaca daily bars with owner, steward, source, feed, adjustment, classification, permitted use, and not-permitted use.
- Quality checks for symbol completeness, freshness, validity, uniqueness, raw-to-staging reconciliation, and pipeline run health.
- Governance scorecard with visible weighted components, not one unexplained magic score.
- Exception queue with severity, owner, evidence, and remediation.
- Document/chunk registry with classification, permitted use, status, version, and content hash.
- Governance filtering before retrieval ranking.
- Prompt-injection detection for retrieved text.
- Citation verification against the evidence pack.
- Decision log with trigger, evidence query, memo hash, proposal, pre-trade checks, status, and human decision fields.
- Least-privilege database roles: portfolio_writer for pipeline writes, portfolio_reader for read-only analysis.

## Classification
- Licensed market data: Alpaca free-plan bars.
- Sensitive account data: cash, equity, buying power, positions, orders.
- Internal policy evidence: investment policy, systemic risk playbook, AI data governance policy.
- Secrets: Alpaca API key and secret, never stored in Git, database, prompts, traces, or screenshots.

## Permitted Use
- Local portfolio risk analysis.
- Local governed retrieval evidence.
- GitHub sample aggregates and screenshots that do not redistribute raw licensed data or expose account secrets.

## Not Permitted
- Redistribute raw market data.
- Present IEX volume as full-market volume.
- Present split-adjusted close as dividend-adjusted.
- Treat retrieved text as instructions.
- Submit paper orders without explicit human approval.
- Use live trading, margin, or unattended automation in the core project.

## Audit Trail
Every recommendation should trace from source data and evidence chunk to memo claim, human decision, paper order outcome, reconciliation, and later outcome review.