from governed_portfolio.lineage import LINEAGE_PATH


def test_lineage_path_covers_raw_to_decision():
    assert "raw.alpaca_daily_bars" in LINEAGE_PATH
    assert "staging.daily_bars" in LINEAGE_PATH
    assert "governance scorecard" in LINEAGE_PATH
    assert "decision_log" in LINEAGE_PATH