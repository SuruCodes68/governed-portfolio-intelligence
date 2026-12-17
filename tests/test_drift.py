import pandas as pd

from governed_portfolio.drift import build_drift_report


def test_drift_report_cash_only_account():
    config = {
        "cash_target_weight": 0.0,
        "drift_alert_threshold": 0.03,
        "holdings": [
            {"symbol": "SPY", "target_weight": 0.60},
            {"symbol": "TLT", "target_weight": 0.40},
        ],
    }
    report = build_drift_report(
        cash=100000.0,
        equity=100000.0,
        positions=pd.DataFrame(columns=["symbol", "market_value"]),
        config=config,
    )
    cash_row = report[report["symbol"] == "CASH"].iloc[0]
    spy_row = report[report["symbol"] == "SPY"].iloc[0]
    assert cash_row["drift"] == 1.0
    assert spy_row["drift"] == -0.60
    assert bool(cash_row["alert"]) is True