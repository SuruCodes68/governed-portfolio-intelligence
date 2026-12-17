import json
from pathlib import Path

from sqlalchemy import text

from governed_portfolio.config import Settings
from governed_portfolio.ingestion import make_engine
from governed_portfolio.retrieval import chunk_markdown, content_hash, tokenize


def sync_corpus_registry(folder: str = "docs/corpus") -> dict:
    settings = Settings.from_env()
    engine = make_engine(settings)
    documents = 0
    chunks = 0

    with engine.begin() as conn:
        for path in sorted(Path(folder).glob("*.md")):
            document_id = path.stem
            raw_text = path.read_text(encoding="utf-8")
            title = document_id.replace("_", " ").title()
            for line in raw_text.splitlines():
                if line.startswith("# "):
                    title = line[2:].strip()
                    break

            conn.execute(
                text(
                    """
                    INSERT INTO governance.documents
                        (document_id, title, source_path, version, owner,
                         classification, permitted_use, status, content_hash)
                    VALUES
                        (:document_id, :title, :source_path, 'v1', 'Suranjana Aryal',
                         'internal', CAST(:permitted_use AS jsonb), 'current',
                         :content_hash)
                    ON CONFLICT (document_id) DO UPDATE SET
                        title = EXCLUDED.title,
                        source_path = EXCLUDED.source_path,
                        content_hash = EXCLUDED.content_hash,
                        updated_at = now()
                    """
                ),
                {
                    "document_id": document_id,
                    "title": title,
                    "source_path": str(path),
                    "permitted_use": json.dumps(["retrieval_evidence"]),
                    "content_hash": content_hash(raw_text),
                },
            )
            documents += 1

            for index, chunk in enumerate(chunk_markdown(document_id, raw_text)):
                conn.execute(
                    text(
                        """
                        INSERT INTO governance.document_chunks
                            (chunk_id, document_id, chunk_index, heading, text,
                             token_count, content_hash, classification,
                             permitted_use, status)
                        VALUES
                            (:chunk_id, :document_id, :chunk_index, :heading, :text,
                             :token_count, :content_hash, :classification,
                             CAST(:permitted_use AS jsonb), :status)
                        ON CONFLICT (chunk_id) DO UPDATE SET
                            heading = EXCLUDED.heading,
                            text = EXCLUDED.text,
                            token_count = EXCLUDED.token_count,
                            content_hash = EXCLUDED.content_hash
                        """
                    ),
                    {
                        "chunk_id": chunk.chunk_id,
                        "document_id": document_id,
                        "chunk_index": index,
                        "heading": chunk.heading,
                        "text": chunk.text,
                        "token_count": len(tokenize(chunk.text)),
                        "content_hash": content_hash(chunk.text),
                        "classification": chunk.classification,
                        "permitted_use": json.dumps(list(chunk.permitted_use)),
                        "status": chunk.status,
                    },
                )
                chunks += 1

    return {"documents": documents, "chunks": chunks}


def main() -> None:
    print(sync_corpus_registry())


if __name__ == "__main__":
    main()