from governed_portfolio.quality import evaluate_symbol_counts, load_contract


def test_contract_has_16_expected_symbols():
    contract = load_contract()
    assert len(contract["expected_symbols"]) == 16
    assert contract["feed"] == "iex"


def test_symbol_completeness_passes():
    check = evaluate_symbol_counts({"SPY": 251, "AAPL": 251}, ["SPY", "AAPL"], 240)
    assert check.status == "passed"


def test_symbol_completeness_fails_when_missing():
    check = evaluate_symbol_counts({"SPY": 251}, ["SPY", "AAPL"], 240)
    assert check.status == "failed"
    assert "AAPL" in check.observed