CREATE TABLE IF NOT EXISTS governance.embedding_models (
    model_id TEXT PRIMARY KEY,
    provider TEXT NOT NULL,
    model_name TEXT NOT NULL,
    model_version TEXT NOT NULL,
    dimension INTEGER NOT NULL,
    status TEXT NOT NULL DEFAULT 'active',
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS governance.chunk_embeddings (
    chunk_id TEXT NOT NULL,
    model_id TEXT NOT NULL REFERENCES governance.embedding_models(model_id),
    vector DOUBLE PRECISION[] NOT NULL,
    content_hash TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (chunk_id, model_id)
);