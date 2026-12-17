# Operations Runbook

## Daily Run
Start Docker Desktop, verify PostgreSQL container health, run ingestion, run quality checks, run governance scorecard, review exceptions, then review risk and stress outputs.

## Failure Handling
If Docker engine is not running, start Docker Desktop and wait for healthcheck. If ingestion fails, inspect pipeline_runs, quarantine_records, and data_quality_results before rerunning. Reruns must be idempotent.

## Decision Review
Dry-run proposals remain pending_human_review until Suranjana approves, rejects, or modifies them. No paper order is placed by memo generation.

## Incident Response
If data is stale, incomplete, unclassified, or not permitted, block retrieval and memo generation for that evidence. Create a governance exception with owner, severity, evidence, and remediation.