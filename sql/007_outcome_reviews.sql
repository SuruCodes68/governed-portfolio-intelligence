CREATE TABLE IF NOT EXISTS governance.outcome_reviews (
    review_id UUID PRIMARY KEY,
    decision_id UUID NOT NULL REFERENCES governance.decision_log(decision_id),
    horizon_trading_days INTEGER NOT NULL,
    scheduled_for DATE NOT NULL,
    status TEXT NOT NULL DEFAULT 'scheduled',
    portfolio_return NUMERIC,
    benchmark_return NUMERIC,
    excess_return NUMERIC,
    max_drawdown NUMERIC,
    trigger_persisted BOOLEAN,
    notes TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (decision_id, horizon_trading_days)
);