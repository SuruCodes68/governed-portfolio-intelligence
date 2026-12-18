# Scheduling

The daily runner is dry-run by default:

    python -m governed_portfolio.daily_run

Execute the governed daily pipeline explicitly:

    python -m governed_portfolio.daily_run --execute

Steps run in order: ingestion, account snapshot, quality, governance
scorecard, retrieval registry sync, AI governance. The runner stops on the
first failed step and never places a paper order.

Windows Task Scheduler example, run only after reviewing paths and time:

    schtasks /Create /TN "Governed Portfolio Daily" /SC WEEKLY /D MON,TUE,WED,THU,FRI /ST 14:00 /TR "powershell -NoProfile -ExecutionPolicy Bypass -Command \"Set-Location 'C:\Users\karki\OneDrive\Documents\GitHub\Python Projects\governed-portfolio-intelligence'; .venv\Scripts\Activate.ps1; `$env:PYTHONPATH='src'; python -m governed_portfolio.daily_run --execute\""

Prerequisites: laptop awake, Docker Desktop running, PostgreSQL container
healthy, local .env present. Scheduling does not approve trades; human review
remains required before any paper order.