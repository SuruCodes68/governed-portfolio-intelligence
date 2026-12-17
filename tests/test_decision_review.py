import pytest

from governed_portfolio.decision_review import validate_decision


def test_validate_decision_accepts_approve():
    assert validate_decision(" Approve ", "") == "approve"


def test_validate_decision_rejects_unknown():
    with pytest.raises(ValueError):
        validate_decision("buy_now", "")


def test_modify_requires_notes():
    with pytest.raises(ValueError):
        validate_decision("modify", "")