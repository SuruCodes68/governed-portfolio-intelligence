CREATE TABLE IF NOT EXISTS governance.decision_log (
    decision_id UUID PRIMARY KEY,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    trigger TEXT NOT NULL,
    evidence_query TEXT NOT NULL,
    memo_hash TEXT NOT NULL,
    proposal JSONB NOT NULL,
    pre_trade_checks JSONB NOT NULL,
    status TEXT NOT NULL DEFAULT 'pending_human_review',
    human_decision TEXT,
    human_notes TEXT,
    decided_at TIMESTAMPTZ
);