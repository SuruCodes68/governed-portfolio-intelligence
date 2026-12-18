import json
import os
import urllib.request
from collections.abc import Callable
from dataclasses import dataclass

from governed_portfolio.llm_adapter import (
    build_llm_prompt,
    deterministic_fallback_memo,
    pack_context,
    unsupported_claims,
)
from governed_portfolio.memo import build_evidence_pack, verify_citations

DEFAULT_OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2:3b")
DEFAULT_OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")


@dataclass(frozen=True)
class GovernedMemoResult:
    text: str
    source: str
    model: str
    fallback_reason: str | None = None


def call_ollama(
    prompt: str,
    model: str = DEFAULT_OLLAMA_MODEL,
    base_url: str = DEFAULT_OLLAMA_BASE_URL,
    timeout_seconds: int = 60,
) -> str:
    payload = {
        "model": model,
        "prompt": prompt,
        "stream": False,
        "options": {"temperature": 0},
    }
    request = urllib.request.Request(
        f"{base_url.rstrip('/')}/api/generate",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=timeout_seconds) as response:
        body = json.loads(response.read().decode("utf-8"))
    text = str(body.get("response", "")).strip()
    if not text:
        raise ValueError("Ollama returned an empty response")
    return text


def _fallback(
    trigger: str,
    metric_summary: str,
    query: str,
    model: str,
    reason: str,
) -> GovernedMemoResult:
    return GovernedMemoResult(
        text=deterministic_fallback_memo(trigger, metric_summary, query),
        source="deterministic_fallback",
        model=model,
        fallback_reason=reason,
    )


def generate_governed_memo(
    trigger: str,
    metric_summary: str,
    query: str,
    model: str = DEFAULT_OLLAMA_MODEL,
    caller: Callable[..., str] = call_ollama,
) -> GovernedMemoResult:
    evidence = build_evidence_pack(query, top_k=4)
    packed = pack_context(evidence)
    prompt = build_llm_prompt(trigger, metric_summary, packed)
    current_prompt = prompt
    text = ""
    invalid_citations: list[str] = []
    unsupported: list[str] = []
    for attempt in range(2):
        try:
            text = caller(current_prompt, model=model).strip()
        except (OSError, ValueError) as exc:
            return _fallback(trigger, metric_summary, query, model, f"Ollama unavailable: {exc}")
        invalid_citations = verify_citations(text, evidence)
        unsupported = unsupported_claims(text, packed.citation_ids)
        if not invalid_citations and not unsupported:
            break
        if attempt == 0:
            current_prompt = (
                prompt
                + "\n\nRepair your previous output. It failed governance checks: "
                + f"invalid citations={invalid_citations}; unsupported claims={unsupported}. "
                + "Rewrite exactly 3 bullet lines. Do not include any numbers or percentages. "
                + "Each bullet must end with one copied evidence ID in square brackets, then a period."
            )
    else:
        reason = f"LLM output failed checks: invalid={invalid_citations}, unsupported={unsupported}"
        return _fallback(trigger, metric_summary, query, model, reason)

    footer = "\n\nHuman Decision Required: approve, reject, or modify. No order placed."
    return GovernedMemoResult(
        text=text + footer,
        source="ollama",
        model=model,
    )


def main() -> None:
    result = generate_governed_memo(
        trigger="AI concentration unwind scenario estimated -7.30% portfolio impact.",
        metric_summary="Target portfolio beta to SPY is 0.8989; AI unwind estimate is -7.30%.",
        query="AI concentration high beta NVDA QQQ human approval systemic risk",
    )
    print(f"Source: {result.source}")
    print(f"Model: {result.model}")
    print(f"Fallback reason: {result.fallback_reason}")
    print()
    print(result.text)


if __name__ == "__main__":
    main()