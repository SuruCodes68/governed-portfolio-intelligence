import pandas as pd

from governed_portfolio.portfolio import load_portfolio_config
from governed_portfolio.risk import risk_summary
from governed_portfolio.risk_report import load_close_prices


def portfolio_beta(weights: pd.Series, betas: pd.Series) -> float:
    aligned = pd.concat([weights, betas], axis=1, join="inner")
    aligned.columns = ["weight", "beta"]
    return float((aligned["weight"] * aligned["beta"]).sum())


def beta_shock_return(weights: pd.Series, betas: pd.Series, market_shock: float) -> float:
    return portfolio_beta(weights, betas) * market_shock


def direct_shock_return(weights: pd.Series, shocks: dict[str, float]) -> float:
    return float(sum(weights.get(symbol, 0.0) * shock for symbol, shock in shocks.items()))


def stress_scenarios(weights: pd.Series, betas: pd.Series) -> pd.DataFrame:
    scenarios = [
        {
            "scenario": "market_down_10pct_beta_implied",
            "estimated_return": beta_shock_return(weights, betas, -0.10),
            "assumption": "SPY -10%; each holding moves by beta x SPY",
        },
        {
            "scenario": "market_down_20pct_beta_implied",
            "estimated_return": beta_shock_return(weights, betas, -0.20),
            "assumption": "SPY -20%; linear beta approximation",
        },
        {
            "scenario": "rates_up_duration_shock",
            "estimated_return": direct_shock_return(weights, {"TLT": -0.12, "GLD": -0.04}),
            "assumption": "TLT -12%, GLD -4%; other holdings unchanged",
        },
        {
            "scenario": "credit_and_bank_stress",
            "estimated_return": direct_shock_return(
                weights, {"JPM": -0.25, "SPY": -0.08, "QQQ": -0.10}
            ),
            "assumption": "JPM -25%, SPY -8%, QQQ -10%",
        },
        {
            "scenario": "energy_shock",
            "estimated_return": direct_shock_return(
                weights, {"XOM": 0.15, "SPY": -0.05, "AMZN": -0.06}
            ),
            "assumption": "XOM +15%, SPY -5%, AMZN -6%",
        },
        {
            "scenario": "ai_concentration_unwind",
            "estimated_return": direct_shock_return(
                weights,
                {"NVDA": -0.35, "QQQ": -0.18, "MSFT": -0.15, "AAPL": -0.12},
            ),
            "assumption": "NVDA -35%, QQQ -18%, MSFT -15%, AAPL -12%",
        },
    ]
    frame = pd.DataFrame(scenarios)
    frame["estimated_loss_on_100k"] = frame["estimated_return"] * 100_000
    return frame.sort_values("estimated_return")


def main() -> None:
    config = load_portfolio_config()
    weights = pd.Series(
        {item["symbol"]: item["target_weight"] for item in config["holdings"]}
    )
    prices = load_close_prices()
    summary = risk_summary(prices, benchmark="SPY")
    betas = summary["beta_to_spy"]
    print(f"Target portfolio beta to SPY: {portfolio_beta(weights, betas):.4f}")
    print("Stress scenarios are linear approximations, not predictions.")
    scenarios = stress_scenarios(weights, betas)
    print(scenarios.round(4).to_string(index=False))


if __name__ == "__main__":
    main()