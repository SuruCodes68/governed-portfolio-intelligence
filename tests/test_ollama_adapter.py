import re

from governed_portfolio.ollama_adapter import generate_governed_memo


def _fake_caller(prompt: str, model: str) -> str:
    citations = re.findall(r"\[[^\]]+::chunk-\d+\]", prompt)
    citation = next(c for c in citations if c != "[document::chunk-0]")
    return f"Evidence supports reviewing concentration before action {citation}."


def _failing_caller(prompt: str, model: str) -> str:
    raise OSError("connection refused")


def _invalid_caller(prompt: str, model: str) -> str:
    return "Evidence supports reviewing concentration [unknown::chunk-9]."


def test_ollama_memo_accepts_valid_citation() -> None:
    result = generate_governed_memo(
        "AI concentration risk",
        "Beta is 0.8989.",
        "AI concentration human approval systemic risk",
        caller=_fake_caller,
    )
    assert result.source == "ollama"
    assert result.fallback_reason is None
    assert "No order placed" in result.text


def test_ollama_unavailable_uses_deterministic_fallback() -> None:
    result = generate_governed_memo(
        "AI concentration risk",
        "Beta is 0.8989.",
        "AI concentration human approval systemic risk",
        caller=_failing_caller,
    )
    assert result.source == "deterministic_fallback"
    assert "Ollama unavailable" in result.fallback_reason


def test_invalid_citation_uses_deterministic_fallback() -> None:
    result = generate_governed_memo(
        "AI concentration risk",
        "Beta is 0.8989.",
        "AI concentration human approval systemic risk",
        caller=_invalid_caller,
    )
    assert result.source == "deterministic_fallback"
    assert "failed checks" in result.fallback_reason

def test_repair_retry_can_fix_output() -> None:
    calls = {"count": 0}

    def repairing_caller(prompt: str, model: str) -> str:
        calls["count"] += 1
        if calls["count"] == 1:
            return "This is a long uncited claim about concentration risk that should fail governance checks."
        return _fake_caller(prompt, model)

    result = generate_governed_memo(
        "AI concentration risk",
        "Beta is 0.8989.",
        "AI concentration human approval systemic risk",
        caller=repairing_caller,
    )
    assert result.source == "ollama"
    assert calls["count"] == 2