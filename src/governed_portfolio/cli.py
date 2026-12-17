import typer

from governed_portfolio.ai_governance import ai_governance_report
from governed_portfolio.benchmark import write_benchmark_report
from governed_portfolio.drift import build_drift_report, latest_account_state
from governed_portfolio.governance import build_governance_scorecard
from governed_portfolio.hybrid_retrieval import HybridRetriever, evaluate_retriever
from governed_portfolio.lineage import trace_symbol
from governed_portfolio.memo import build_risk_memo
from governed_portfolio.quality import run_quality_checks
from governed_portfolio.query_planner import plan_query
from governed_portfolio.retrieval import load_corpus
from governed_portfolio.sample_export import export_sample_aggregates
from governed_portfolio.tail_risk import (
    correlation_breakdown,
    expected_shortfall,
    historical_var,
    portfolio_returns,
)

app = typer.Typer(help="Governed Portfolio Intelligence CLI")


@app.command()
def quality() -> None:
    """Run data quality checks."""
    for check in run_quality_checks():
        typer.echo(f"{check.status.upper()}: {check.name} observed={check.observed}")


@app.command()
def governance() -> None:
    """Run governance scorecard."""
    result = build_governance_scorecard()
    typer.echo(f"Governance score: {result['overall_score']:.1f} / 100")
    typer.echo(f"Open exceptions created: {len(result['exceptions'])}")


@app.command()
def retrieval() -> None:
    """Evaluate governed hybrid retrieval."""
    retriever = HybridRetriever(load_corpus())
    result = evaluate_retriever(retriever, top_k=3)
    typer.echo(f"Recall@3: {result['recall_at_k']:.3f}")
    typer.echo(f"MRR: {result['mrr']:.3f}")


@app.command()
def lineage(symbol: str = "NVDA") -> None:
    """Trace lineage for one symbol."""
    trace = trace_symbol(symbol)
    typer.echo(trace["lineage_path"])
    typer.echo(f"Staging: {trace['staging']}")
    typer.echo(f"Latest decision: {trace['latest_decision']}")


@app.command()
def memo() -> None:
    """Print cited risk memo."""
    typer.echo(
        build_risk_memo(
            trigger="AI concentration unwind scenario review.",
            metric_summary="Deterministic stress and beta metrics are in the dashboard.",
            query="AI concentration high beta NVDA QQQ human approval systemic risk",
            recommendation="Review concentration before any paper order.",
        )
    )


@app.command("export-sample")
def export_sample() -> None:
    """Export GitHub-safe sample aggregates."""
    typer.echo(export_sample_aggregates())




@app.command("ai-governance")
def ai_governance_command() -> None:
    report = ai_governance_report()
    typer.echo(f"AI governance score: {report['score']}/100")
    for name, passed in report["checks"].items():
        typer.echo(f"{'PASS' if passed else 'FAIL'} {name}")


@app.command()
def benchmark() -> None:
    results = write_benchmark_report()
    for result in results:
        typer.echo(result)
    typer.echo("Wrote docs/BENCHMARK.md")


@app.command()
def drift() -> None:
    cash, equity, positions = latest_account_state()
    report = build_drift_report(cash, equity, positions)
    typer.echo(report.to_string(index=False))


@app.command("tail-risk")
def tail_risk_command() -> None:
    from governed_portfolio.portfolio import load_portfolio_config
    from governed_portfolio.risk_report import load_close_prices

    prices = load_close_prices()
    config = load_portfolio_config()
    weights = {
        item["symbol"]: item["target_weight"] for item in config["holdings"]
    }
    import pandas as pd

    returns = portfolio_returns(prices, pd.Series(weights))
    typer.echo(f"VaR 95%: {historical_var(returns, 0.95):.4%}")
    typer.echo(f"Expected Shortfall 95%: {expected_shortfall(returns, 0.95):.4%}")
    typer.echo(correlation_breakdown(prices[list(weights)]))


@app.command("plan-query")
def plan_query_command(question: str) -> None:
    typer.echo(plan_query(question))

if __name__ == "__main__":
    app()