CREATE SCHEMA IF NOT EXISTS raw;
CREATE SCHEMA IF NOT EXISTS staging;
CREATE SCHEMA IF NOT EXISTS analytics;
CREATE SCHEMA IF NOT EXISTS governance;

CREATE TABLE IF NOT EXISTS governance.pipeline_runs (
    run_id UUID PRIMARY KEY,
    source TEXT NOT NULL,
    started_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    finished_at TIMESTAMPTZ,
    status TEXT NOT NULL,
    row_count INTEGER,
    metadata JSONB NOT NULL DEFAULT '{}'::jsonb
);

CREATE TABLE IF NOT EXISTS raw.alpaca_daily_bars (
    id BIGSERIAL PRIMARY KEY,
    run_id UUID NOT NULL REFERENCES governance.pipeline_runs(run_id),
    symbol TEXT NOT NULL,
    bar_timestamp TIMESTAMPTZ NOT NULL,
    payload JSONB NOT NULL,
    content_hash TEXT NOT NULL,
    ingested_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (symbol, bar_timestamp, content_hash)
);

CREATE TABLE IF NOT EXISTS staging.daily_bars (
    symbol TEXT NOT NULL,
    trading_date DATE NOT NULL,
    open NUMERIC NOT NULL,
    high NUMERIC NOT NULL,
    low NUMERIC NOT NULL,
    close NUMERIC NOT NULL,
    volume NUMERIC NOT NULL,
    trade_count NUMERIC,
    vwap NUMERIC,
    source_feed TEXT NOT NULL,
    adjustment TEXT NOT NULL,
    run_id UUID NOT NULL REFERENCES governance.pipeline_runs(run_id),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (symbol, trading_date),
    CHECK (open > 0 AND high > 0 AND low > 0 AND close > 0),
    CHECK (high >= low),
    CHECK (volume >= 0)
);

CREATE TABLE IF NOT EXISTS governance.quarantine_records (
    id BIGSERIAL PRIMARY KEY,
    run_id UUID NOT NULL REFERENCES governance.pipeline_runs(run_id),
    source TEXT NOT NULL,
    record_key TEXT NOT NULL,
    reason TEXT NOT NULL,
    payload JSONB NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS governance.data_quality_results (
    id BIGSERIAL PRIMARY KEY,
    run_id UUID NOT NULL REFERENCES governance.pipeline_runs(run_id),
    check_name TEXT NOT NULL,
    status TEXT NOT NULL,
    observed_value TEXT,
    expected_value TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);