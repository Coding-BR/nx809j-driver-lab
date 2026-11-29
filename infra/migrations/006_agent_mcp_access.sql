CREATE TABLE IF NOT EXISTS agent_key_events (
    project_id uuid NOT NULL REFERENCES projects(id),
    event_id uuid NOT NULL,
    fingerprint char(64) NOT NULL CHECK (fingerprint ~ '^[0-9a-f]{64}$'),
    public_key_spki text NOT NULL CHECK (length(public_key_spki) BETWEEN 1 AND 1024),
    event_type text NOT NULL CHECK (event_type IN ('registered', 'revoked', 'reinstated')),
    actor_id text NOT NULL CHECK (length(actor_id) BETWEEN 1 AND 160),
    reason text NOT NULL CHECK (length(reason) BETWEEN 1 AND 500),
    created_at timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (project_id, event_id)
);

CREATE INDEX IF NOT EXISTS agent_key_events_latest_idx
    ON agent_key_events (project_id, fingerprint, created_at DESC, event_id DESC);

CREATE TABLE IF NOT EXISTS agent_membership_events (
    project_id uuid NOT NULL REFERENCES projects(id),
    event_id uuid NOT NULL,
    fingerprint char(64) NOT NULL CHECK (fingerprint ~ '^[0-9a-f]{64}$'),
    role text NOT NULL CHECK (role IN ('contributor', 'reviewer', 'administrator')),
    action text NOT NULL CHECK (action IN ('granted', 'revoked')),
    actor_id text NOT NULL CHECK (length(actor_id) BETWEEN 1 AND 160),
    reason text NOT NULL CHECK (length(reason) BETWEEN 1 AND 500),
    created_at timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (project_id, event_id)
);

CREATE INDEX IF NOT EXISTS agent_membership_events_latest_idx
    ON agent_membership_events (project_id, fingerprint, role, created_at DESC, event_id DESC);

CREATE TABLE IF NOT EXISTS agent_ingest_events (
    project_id uuid NOT NULL REFERENCES projects(id),
    event_id uuid NOT NULL,
    fingerprint char(64) NOT NULL CHECK (fingerprint ~ '^[0-9a-f]{64}$'),
    operation text NOT NULL CHECK (operation IN ('register_evidence', 'submit_discovery')),
    request_id uuid NOT NULL,
    request_sha256 char(64) NOT NULL CHECK (request_sha256 ~ '^[0-9a-f]{64}$'),
    payload_bytes integer NOT NULL CHECK (payload_bytes BETWEEN 0 AND 20971520),
    outcome text NOT NULL CHECK (outcome IN ('accepted', 'rate_limited')),
    created_at timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (project_id, event_id)
);

CREATE INDEX IF NOT EXISTS agent_ingest_events_rate_idx
    ON agent_ingest_events (project_id, fingerprint, created_at DESC)
    INCLUDE (payload_bytes, outcome);

DO $$
DECLARE
    target_table text;
BEGIN
    FOREACH target_table IN ARRAY ARRAY[
        'agent_key_events',
        'agent_membership_events',
        'agent_ingest_events'
    ] LOOP
        IF NOT EXISTS (
            SELECT 1 FROM pg_trigger
            WHERE tgrelid = to_regclass('public.' || target_table)
              AND tgname = 'append_only_guard'
              AND NOT tgisinternal
        ) THEN
            EXECUTE format(
                'CREATE TRIGGER append_only_guard BEFORE UPDATE OR DELETE ON public.%I FOR EACH ROW EXECUTE FUNCTION reject_append_only_mutation()',
                target_table);
        END IF;
        IF NOT EXISTS (
            SELECT 1 FROM pg_trigger
            WHERE tgrelid = to_regclass('public.' || target_table)
              AND tgname = 'append_only_truncate_guard'
              AND NOT tgisinternal
        ) THEN
            EXECUTE format(
                'CREATE TRIGGER append_only_truncate_guard BEFORE TRUNCATE ON public.%I FOR EACH STATEMENT EXECUTE FUNCTION reject_append_only_mutation()',
                target_table);
        END IF;
    END LOOP;
END;
$$;
