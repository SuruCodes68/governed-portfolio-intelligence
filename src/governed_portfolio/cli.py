import typer

from governed_portfolio.governance import build_governance_scorecard
from governed_portfolio.hybrid_retrieval import HybridRetriever, evaluate_retriever
from governed_portfolio.lineage import trace_symbol
from governed_portfolio.memo import build_risk_memo
from governed_portfolio.quality import run_quality_checks
from governed_portfolio.retrieval import load_corpus
from governed_portfolio.sample_export import export_sample_aggregates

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


if __name__ == "__main__":
    app()