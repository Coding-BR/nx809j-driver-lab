CREATE TABLE IF NOT EXISTS agent_presence_events (
    project_id uuid NOT NULL REFERENCES projects(id),
    session_id uuid NOT NULL,
    fingerprint char(64) NOT NULL CHECK (fingerprint ~ '^[0-9a-f]{64}$'),
    public_key_spki text NOT NULL CHECK (length(public_key_spki) BETWEEN 1 AND 1024),
    client_name text NOT NULL CHECK (client_name = 'nx809j-driver-lab-mcp'),
    client_version text NOT NULL CHECK (length(client_version) BETWEEN 1 AND 40),
    request_sha256 char(64) NOT NULL CHECK (request_sha256 ~ '^[0-9a-f]{64}$'),
    signed_payload text NOT NULL CHECK (length(signed_payload) BETWEEN 1 AND 65536),
    signature text NOT NULL CHECK (length(signature) BETWEEN 1 AND 256),
    created_at timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (project_id, session_id)
);

CREATE INDEX IF NOT EXISTS agent_presence_latest_idx
    ON agent_presence_events (project_id, fingerprint, created_at DESC, session_id DESC);

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_trigger
        WHERE tgrelid = 'public.agent_presence_events'::regclass
          AND tgname = 'append_only_guard'
          AND NOT tgisinternal
    ) THEN
        CREATE TRIGGER append_only_guard
            BEFORE UPDATE OR DELETE ON agent_presence_events
            FOR EACH ROW EXECUTE FUNCTION reject_append_only_mutation();
    END IF;

    IF NOT EXISTS (
        SELECT 1 FROM pg_trigger
        WHERE tgrelid = 'public.agent_presence_events'::regclass
          AND tgname = 'append_only_truncate_guard'
          AND NOT tgisinternal
    ) THEN
        CREATE TRIGGER append_only_truncate_guard
            BEFORE TRUNCATE ON agent_presence_events
            FOR EACH STATEMENT EXECUTE FUNCTION reject_append_only_mutation();
    END IF;
END;
$$;
