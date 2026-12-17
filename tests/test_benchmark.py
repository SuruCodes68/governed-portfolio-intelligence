from governed_portfolio.benchmark import run_benchmark


def test_benchmark_includes_hybrid_and_long_context():
    results = run_benchmark()
    methods = {result["method"] for result in results}
    assert "Hybrid RRF" in methods
    assert "Long-context proxy" in methods
    hybrid = next(result for result in results if result["method"] == "Hybrid RRF")
    long_context = next(
        result for result in results if result["method"] == "Long-context proxy"
    )
    assert hybrid["avg_context_chars"] < long_context["avg_context_chars"]