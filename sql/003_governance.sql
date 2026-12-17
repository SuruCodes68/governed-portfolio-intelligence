CREATE TABLE IF NOT EXISTS governance.data_assets (
    asset_id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    owner TEXT NOT NULL,
    steward TEXT NOT NULL,
    source TEXT NOT NULL,
    classification TEXT NOT NULL,
    permitted_use JSONB NOT NULL DEFAULT '[]',
    not_permitted JSONB NOT NULL DEFAULT '[]',
    lineage JSONB NOT NULL DEFAULT '{}',
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS governance.scorecard_runs (
    scorecard_id UUID PRIMARY KEY,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    overall_score NUMERIC NOT NULL,
    components JSONB NOT NULL
);

CREATE TABLE IF NOT EXISTS governance.exceptions (
    exception_id UUID PRIMARY KEY,
    scorecard_id UUID REFERENCES governance.scorecard_runs(scorecard_id),
    check_name TEXT NOT NULL,
    severity TEXT NOT NULL,
    owner TEXT NOT NULL,
    evidence TEXT NOT NULL,
    remediation TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'open',
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);