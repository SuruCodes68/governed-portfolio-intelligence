import pandas as pd

from governed_portfolio.decisions import run_pre_trade_checks


def test_pre_trade_checks_pass_for_valid_proposal():
    proposal = pd.DataFrame(
        {
            "target_value": [20000.0, 10000.0],
            "target_weight": [0.20, 0.10],
        }
    )
    checks = run_pre_trade_checks(proposal, equity=100000.0)
    assert checks["paper_only"] is True
    assert checks["dry_run_only"] is True
    assert checks["human_approval_required"] is True
    assert checks["no_margin"] is True
    assert checks["max_single_holding_ok"] is True


def test_pre_trade_checks_block_margin_and_concentration():
    proposal = pd.DataFrame(
        {
            "target_value": [120000.0],
            "target_weight": [0.40],
        }
    )
    checks = run_pre_trade_checks(proposal, equity=100000.0)
    assert checks["no_margin"] is False
    assert checks["max_single_holding_ok"] is False