from governed_portfolio.query_planner import plan_query


def test_metric_question_routes_to_deterministic_metrics():
    plan = plan_query("What is NVDA beta and volatility?")
    assert plan.route == "deterministic_metrics"
    assert plan.needs_metrics is True


def test_policy_question_routes_to_documents():
    plan = plan_query("What does policy say about human approval?")
    assert plan.route == "governed_documents"
    assert plan.needs_documents is True


def test_mixed_question_routes_to_combination():
    plan = plan_query("Why is NVDA concentration risky and what is stress loss?")
    assert plan.route == "combination"
    assert plan.needs_metrics is True
    assert plan.needs_documents is True