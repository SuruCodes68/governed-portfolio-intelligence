import os
from dataclasses import dataclass

from dotenv import load_dotenv


@dataclass(frozen=True)
class Settings:
    alpaca_api_key: str
    alpaca_api_secret: str
    alpaca_paper: bool
    alpaca_data_feed: str
    database_url: str

    @classmethod
    def from_env(cls) -> "Settings":
        load_dotenv()

        api_key = os.getenv("ALPACA_API_KEY", "").strip()
        api_secret = os.getenv("ALPACA_API_SECRET", "").strip()
        paper_value = os.getenv("ALPACA_PAPER", "").strip().lower()
        data_feed = os.getenv("ALPACA_DATA_FEED", "iex").strip().lower()
        database_url = os.getenv("DATABASE_URL", "").strip()

        if not api_key or api_key == "replace_with_paper_key":
            raise ValueError("ALPACA_API_KEY is missing or still a placeholder.")
        if not api_secret or api_secret == "replace_with_paper_secret":
            raise ValueError("ALPACA_API_SECRET is missing or still a placeholder.")
        if paper_value != "true":
            raise ValueError("ALPACA_PAPER must be true. This project is paper-only.")
        if data_feed != "iex":
            raise ValueError("ALPACA_DATA_FEED must be iex for the Alpaca free plan.")
        if not database_url:
            raise ValueError("DATABASE_URL is missing.")

        return cls(
            alpaca_api_key=api_key,
            alpaca_api_secret=api_secret,
            alpaca_paper=True,
            alpaca_data_feed=data_feed,
            database_url=database_url,
        )
