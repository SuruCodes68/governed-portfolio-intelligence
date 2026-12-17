import pytest

from governed_portfolio.config import Settings


def set_valid_env(monkeypatch):
    monkeypatch.setenv("ALPACA_API_KEY", "test-key")
    monkeypatch.setenv("ALPACA_API_SECRET", "test-secret")
    monkeypatch.setenv("ALPACA_PAPER", "true")
    monkeypatch.setenv("ALPACA_DATA_FEED", "iex")
    monkeypatch.setenv("DATABASE_URL", "postgresql://example")


def test_valid_settings_load(monkeypatch):
    set_valid_env(monkeypatch)
    settings = Settings.from_env()
    assert settings.alpaca_paper is True
    assert settings.alpaca_data_feed == "iex"


def test_live_trading_is_rejected(monkeypatch):
    set_valid_env(monkeypatch)
    monkeypatch.setenv("ALPACA_PAPER", "false")
    with pytest.raises(ValueError, match="paper-only"):
        Settings.from_env()


def test_placeholder_secret_is_rejected(monkeypatch):
    set_valid_env(monkeypatch)
    monkeypatch.setenv("ALPACA_API_SECRET", "replace_with_paper_secret")
    with pytest.raises(ValueError, match="placeholder"):
        Settings.from_env()
