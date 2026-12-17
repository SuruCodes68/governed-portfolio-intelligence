from governed_portfolio.ingestion import content_hash, validate_bar


def test_content_hash_is_deterministic():
    payload = {"symbol": "SPY", "close": 100.0}
    assert content_hash(payload) == content_hash(dict(reversed(list(payload.items()))))


def test_valid_bar_passes():
    row = {"open": 10, "high": 12, "low": 9, "close": 11, "volume": 1000}
    assert validate_bar(row) == []


def test_invalid_bar_is_flagged():
    row = {"open": 10, "high": 8, "low": 9, "close": 11, "volume": -1}
    errors = validate_bar(row)
    assert "high must be >= low" in errors
    assert "volume must be >= 0" in errors