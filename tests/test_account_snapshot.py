from governed_portfolio.account_snapshot import reconciliation_difference


def test_reconciliation_difference():
    assert reconciliation_difference(100_000.0, 0.0, 100_000.0) == 0.0
    assert reconciliation_difference(40_000.0, 60_000.0, 100_000.0) == 0.0
    assert reconciliation_difference(40_000.0, 59_000.0, 100_000.0) == -1_000.0