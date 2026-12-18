import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from governed_portfolio.benchmark import FusionRetriever
from governed_portfolio.embeddings import EmbeddingIndex
from governed_portfolio.governance import build_governance_scorecard
from governed_portfolio.hybrid_retrieval import HybridRetriever, evaluate_retriever
from governed_portfolio.memo import build_risk_memo
from governed_portfolio.portfolio import allocation_preview, load_portfolio_config
from governed_portfolio.quality import run_quality_checks
from governed_portfolio.retrieval import BM25Index, load_corpus
from governed_portfolio.risk import risk_summary
from governed_portfolio.risk_report import load_close_prices
from governed_portfolio.systemic import portfolio_beta, stress_scenarios


@st.cache_resource
def build_dashboard_retriever():
    chunks = load_corpus()
    try:
        from governed_portfolio.semantic_embeddings import SentenceTransformerEmbedder

        semantic_index = EmbeddingIndex(
            chunks,
            embedder=SentenceTransformerEmbedder(),
        )
        return FusionRetriever([BM25Index(chunks), semantic_index]), "BM25 + semantic RRF"
    except (ImportError, OSError, RuntimeError, ValueError):
        return HybridRetriever(chunks), "BM25 + TF-IDF RRF fallback"
st.set_page_config(page_title="Governed Portfolio Intelligence", layout="wide")
st.title("Governed Portfolio Intelligence")
st.caption(
    "Paper portfolio decision support with governed data, risk analytics, "
    "hybrid retrieval, cited evidence, and human approval. No live trading."
)

prices = load_close_prices()
summary = risk_summary(prices, benchmark="SPY")
config = load_portfolio_config()
weights = pd.Series(
    {item["symbol"]: item["target_weight"] for item in config["holdings"]}
)
betas = summary["beta_to_spy"]
preview = allocation_preview(config, prices.iloc[-1], equity=100_000.0)
scenarios = stress_scenarios(weights, betas)

col1, col2, col3, col4 = st.columns(4)
col1.metric("Symbols", len(prices.columns))
col2.metric("Trading days", len(prices))
col3.metric("Latest bar", str(prices.index.max()))
col4.metric("Target beta to SPY", f"{portfolio_beta(weights, betas):.4f}")

tab_risk, tab_stress, tab_governance, tab_retrieval, tab_memo = st.tabs(
    ["Risk", "Stress Lab", "Governance", "Retrieval", "Memo"]
)

with tab_risk:
    st.subheader("Risk summary from staging.daily_bars")
    st.dataframe(summary.round(4), width="stretch")
    st.subheader("Normalized price paths")
    selected_symbols = st.multiselect(
        "Symbols to compare",
        options=list(prices.columns),
        default=["SPY", "QQQ", "NVDA", "AAPL", "TLT", "GLD"],
    )
    if selected_symbols:
        normalized = prices[selected_symbols].div(
            prices[selected_symbols].iloc[0]
        ) * 100
        normalized_long = normalized.reset_index().melt(
            id_vars="trading_date",
            var_name="symbol",
            value_name="normalized_price",
        )
        fig = px.line(
            normalized_long,
            x="trading_date",
            y="normalized_price",
            color="symbol",
            title="Price path rebased to 100 at start of window",
        )
        st.plotly_chart(fig, width="stretch")
    st.subheader("Dry-run target allocation")
    st.dataframe(preview.round(4), width="stretch")

with tab_stress:
    st.subheader("Systemic and concentration stress scenarios")
    st.warning("Linear scenario approximations, not predictions.")
    st.dataframe(scenarios.round(4), width="stretch")
    fig = px.bar(
        scenarios,
        x="scenario",
        y="estimated_return",
        title="Estimated scenario return",
    )
    st.plotly_chart(fig, width="stretch")

with tab_governance:
    st.subheader("Data quality checks")
    checks = run_quality_checks()
    st.dataframe(
        pd.DataFrame(
            [
                {
                    "check": check.name,
                    "status": check.status,
                    "observed": check.observed,
                    "expected": check.expected,
                }
                for check in checks
            ]
        ),
        width="stretch",
    )
    if st.button("Run governance scorecard"):
        result = build_governance_scorecard()
        st.metric("Governance score", f"{result['overall_score']:.1f} / 100")
        st.dataframe(pd.DataFrame(result["components"]), width="stretch")
        st.write(f"Open exceptions created: {len(result['exceptions'])}")

with tab_retrieval:
    st.subheader("Governed hybrid retrieval: BM25 + semantic RRF")
    retriever, retriever_name = build_dashboard_retriever()
    st.caption(f"Retriever: {retriever_name}")
    evaluation = evaluate_retriever(retriever, top_k=3)
    st.metric("Recall@3", f"{evaluation['recall_at_k']:.3f}")
    st.metric("MRR", f"{evaluation['mrr']:.3f}")
    query = st.selectbox(
        "Approved evidence query",
        options=[
            "AI concentration high beta NVDA QQQ human approval systemic risk",
            "human approval before paper order",
            "systemic risk credit contagion liquidity stress",
            "prompt injection retrieved text secrets",
            "drift beyond 3 percentage points review",
        ],
    )
    st.caption(
        "Preset queries only in the review dashboard. "
        "Custom search belongs in an audited exploration mode."
    )
    for chunk, score in retriever.search(query, top_k=5):
        st.markdown(f"**[{chunk.chunk_id}] {chunk.heading}** score={score:.5f}")
        st.write(chunk.text)

with tab_memo:
    st.subheader("Cited risk memo")
    memo = build_risk_memo(
        trigger="AI concentration unwind scenario estimated -7.30% portfolio impact.",
        metric_summary=(
            f"Target portfolio beta to SPY is {portfolio_beta(weights, betas):.4f}. "
            "Market down 20% beta-implied estimate and stress scenarios are shown "
            "in the Stress Lab tab."
        ),
        query="AI concentration high beta NVDA QQQ human approval systemic risk",
        recommendation=(
            "Review NVDA and QQQ concentration before any paper order. "
            "Consider whether target weights still match risk tolerance."
        ),
    )
    st.markdown(memo)

