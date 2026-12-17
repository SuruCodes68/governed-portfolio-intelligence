from dataclasses import dataclass


@dataclass(frozen=True)
class QueryPlan:
    route: str
    needs_metrics: bool
    needs_documents: bool
    needs_account: bool
    reason: str


METRIC_TERMS = {
    "beta",
    "volatility",
    "drawdown",
    "var",
    "expected shortfall",
    "drift",
    "weight",
    "correlation",
    "stress",
    "loss",
}
DOCUMENT_TERMS = {
    "policy",
    "approval",
    "thesis",
    "governance",
    "prompt injection",
    "permitted",
    "runbook",
    "contract",
    "why",
}
ACCOUNT_TERMS = {
    "cash",
    "equity",
    "position",
    "positions",
    "order",
    "orders",
    "buying power",
    "account",
}


def plan_query(question: str) -> QueryPlan:
    lowered = question.lower()
    needs_metrics = any(term in lowered for term in METRIC_TERMS)
    needs_documents = any(term in lowered for term in DOCUMENT_TERMS)
    needs_account = any(term in lowered for term in ACCOUNT_TERMS)

    active = sum([needs_metrics, needs_documents, needs_account])
    if active >= 2:
        route = "combination"
        reason = "Question needs deterministic data plus governed evidence."
    elif needs_metrics:
        route = "deterministic_metrics"
        reason = "Numeric risk question should be calculated, not retrieved."
    elif needs_account:
        route = "account_snapshot"
        reason = "Account question should use reconciled Alpaca snapshot data."
    elif needs_documents:
        route = "governed_documents"
        reason = "Policy or thesis question should use governed retrieval."
    else:
        route = "governed_documents"
        needs_documents = True
        reason = "Default to governed evidence with citation checks."

    return QueryPlan(
        route=route,
        needs_metrics=needs_metrics,
        needs_documents=needs_documents,
        needs_account=needs_account,
        reason=reason,
    )


def main() -> None:
    questions = [
        "What is NVDA beta and volatility?",
        "What does policy say about human approval?",
        "How much cash and equity do we have?",
        "Why is NVDA concentration risky and what is the stress loss?",
    ]
    for question in questions:
        print(question)
        print(plan_query(question))


if __name__ == "__main__":
    main()