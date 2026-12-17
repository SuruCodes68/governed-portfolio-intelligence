CREATE TABLE IF NOT EXISTS governance.documents (
    document_id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    source_path TEXT NOT NULL,
    version TEXT NOT NULL,
    owner TEXT NOT NULL,
    classification TEXT NOT NULL,
    permitted_use JSONB NOT NULL DEFAULT '[]',
    status TEXT NOT NULL DEFAULT 'current',
    content_hash TEXT NOT NULL,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS governance.document_chunks (
    chunk_id TEXT PRIMARY KEY,
    document_id TEXT NOT NULL REFERENCES governance.documents(document_id),
    chunk_index INTEGER NOT NULL,
    heading TEXT,
    text TEXT NOT NULL,
    token_count INTEGER NOT NULL,
    content_hash TEXT NOT NULL,
    classification TEXT NOT NULL,
    permitted_use JSONB NOT NULL DEFAULT '[]',
    status TEXT NOT NULL DEFAULT 'current',
    UNIQUE (document_id, chunk_index)
);