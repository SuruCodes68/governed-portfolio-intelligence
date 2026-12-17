CREATE TABLE IF NOT EXISTS staging.account_snapshots (
    snapshot_id UUID PRIMARY KEY,
    run_id UUID NOT NULL REFERENCES governance.pipeline_runs(run_id),
    captured_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    status TEXT NOT NULL,
    currency TEXT NOT NULL,
    cash NUMERIC NOT NULL,
    equity NUMERIC NOT NULL,
    buying_power NUMERIC NOT NULL,
    portfolio_value NUMERIC
);

CREATE TABLE IF NOT EXISTS staging.position_snapshots (
    snapshot_id UUID NOT NULL REFERENCES staging.account_snapshots(snapshot_id),
    symbol TEXT NOT NULL,
    qty NUMERIC NOT NULL,
    avg_entry_price NUMERIC,
    current_price NUMERIC,
    market_value NUMERIC,
    unrealized_pl NUMERIC,
    PRIMARY KEY (snapshot_id, symbol)
);

CREATE TABLE IF NOT EXISTS staging.order_snapshots (
    order_id TEXT PRIMARY KEY,
    run_id UUID NOT NULL REFERENCES governance.pipeline_runs(run_id),
    symbol TEXT NOT NULL,
    side TEXT NOT NULL,
    qty NUMERIC,
    filled_qty NUMERIC,
    filled_avg_price NUMERIC,
    status TEXT NOT NULL,
    submitted_at TIMESTAMPTZ,
    filled_at TIMESTAMPTZ,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);