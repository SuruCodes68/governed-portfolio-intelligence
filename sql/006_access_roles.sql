DO $$
BEGIN
    IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'portfolio_writer') THEN
        CREATE ROLE portfolio_writer LOGIN PASSWORD 'writer_local_only';
    END IF;
    IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'portfolio_reader') THEN
        CREATE ROLE portfolio_reader LOGIN PASSWORD 'reader_local_only';
    END IF;
END
$$;

GRANT USAGE ON SCHEMA raw, staging, analytics, governance TO portfolio_writer;
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA raw, staging, analytics, governance TO portfolio_writer;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA raw, staging, analytics, governance TO portfolio_writer;

GRANT USAGE ON SCHEMA staging, analytics, governance TO portfolio_reader;
GRANT SELECT ON ALL TABLES IN SCHEMA staging, analytics, governance TO portfolio_reader;
REVOKE ALL ON SCHEMA raw FROM portfolio_reader;