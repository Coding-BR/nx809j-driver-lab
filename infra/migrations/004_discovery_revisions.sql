ALTER TABLE change_events
    ADD COLUMN IF NOT EXISTS revision integer CHECK (revision IS NULL OR revision > 0);

CREATE TABLE IF NOT EXISTS discoveries (
    project_id uuid NOT NULL REFERENCES projects(id),
    id uuid NOT NULL,
    subject_id uuid NOT NULL,
    artifact_sha256 char(64) NOT NULL CHECK (artifact_sha256 ~ '^[0-9a-f]{64}$'),
    semantic_key char(64) NOT NULL CHECK (semantic_key ~ '^[0-9a-f]{64}$'),
    current_revision integer NOT NULL DEFAULT 0 CHECK (current_revision >= 0),
    created_at timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (project_id, id),
    UNIQUE (project_id, semantic_key)
);

CREATE INDEX IF NOT EXISTS discoveries_subject_idx
    ON discoveries (project_id, subject_id, artifact_sha256);

CREATE TABLE IF NOT EXISTS discovery_revisions (
    project_id uuid NOT NULL,
    discovery_id uuid NOT NULL,
    revision integer NOT NULL CHECK (revision > 0),
    kind text NOT NULL,
    predicate text NOT NULL,
    claim text NOT NULL CHECK (length(claim) BETWEEN 1 AND 4096),
    value jsonb NOT NULL,
    canonical_hash char(64) NOT NULL CHECK (canonical_hash ~ '^[0-9a-f]{64}$'),
    author text NOT NULL,
    status text NOT NULL DEFAULT 'pending_review',
    level integer NOT NULL DEFAULT 0 CHECK (level BETWEEN 0 AND 4),
    received_at timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (project_id, discovery_id, revision),
    FOREIGN KEY (project_id, discovery_id)
        REFERENCES discoveries (project_id, id),
    UNIQUE (project_id, canonical_hash)
);

CREATE TABLE IF NOT EXISTS revision_evidence (
    project_id uuid NOT NULL,
    discovery_id uuid NOT NULL,
    revision integer NOT NULL,
    evidence_id uuid NOT NULL,
    PRIMARY KEY (project_id, discovery_id, revision, evidence_id),
    FOREIGN KEY (project_id, discovery_id, revision)
        REFERENCES discovery_revisions (project_id, discovery_id, revision),
    FOREIGN KEY (project_id, evidence_id)
        REFERENCES evidence_records (project_id, evidence_id)
);

CREATE UNIQUE INDEX IF NOT EXISTS contributions_project_event_idx
    ON contributions (project_id, event_id);

CREATE TABLE IF NOT EXISTS discovery_provenance (
    project_id uuid NOT NULL,
    event_id uuid NOT NULL,
    discovery_id uuid NOT NULL,
    revision integer NOT NULL,
    principal text NOT NULL,
    created_at timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (project_id, event_id),
    FOREIGN KEY (project_id, event_id)
        REFERENCES contributions (project_id, event_id),
    FOREIGN KEY (project_id, discovery_id, revision)
        REFERENCES discovery_revisions (project_id, discovery_id, revision)
);

CREATE INDEX IF NOT EXISTS discovery_provenance_revision_idx
    ON discovery_provenance (project_id, discovery_id, revision);

CREATE TABLE IF NOT EXISTS supersessions (
    project_id uuid NOT NULL,
    event_id uuid NOT NULL,
    superseded_event_id uuid NOT NULL,
    created_at timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (project_id, event_id),
    FOREIGN KEY (project_id, event_id)
        REFERENCES discovery_provenance (project_id, event_id),
    FOREIGN KEY (project_id, superseded_event_id)
        REFERENCES discovery_provenance (project_id, event_id),
    CHECK (event_id <> superseded_event_id)
);

CREATE TABLE IF NOT EXISTS discovery_reviews (
    project_id uuid NOT NULL,
    review_id uuid NOT NULL,
    discovery_id uuid NOT NULL,
    revision integer NOT NULL,
    principal text NOT NULL,
    decision text NOT NULL CHECK (length(decision) BETWEEN 1 AND 64),
    reason text NOT NULL CHECK (length(reason) BETWEEN 1 AND 4096),
    created_at timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (project_id, review_id),
    FOREIGN KEY (project_id, discovery_id, revision)
        REFERENCES discovery_revisions (project_id, discovery_id, revision)
);

CREATE INDEX IF NOT EXISTS discovery_reviews_revision_idx
    ON discovery_reviews (project_id, discovery_id, revision, created_at);

CREATE TABLE IF NOT EXISTS discovery_conflicts (
    project_id uuid NOT NULL,
    conflict_id uuid NOT NULL,
    left_discovery_id uuid NOT NULL,
    left_revision integer NOT NULL,
    right_discovery_id uuid NOT NULL,
    right_revision integer NOT NULL,
    principal text NOT NULL,
    reason text NOT NULL CHECK (length(reason) BETWEEN 1 AND 4096),
    created_at timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (project_id, conflict_id),
    UNIQUE (project_id, left_discovery_id, left_revision, right_discovery_id, right_revision),
    FOREIGN KEY (project_id, left_discovery_id, left_revision)
        REFERENCES discovery_revisions (project_id, discovery_id, revision),
    FOREIGN KEY (project_id, right_discovery_id, right_revision)
        REFERENCES discovery_revisions (project_id, discovery_id, revision),
    CHECK ((left_discovery_id, left_revision) < (right_discovery_id, right_revision))
);

CREATE TABLE IF NOT EXISTS ingest_requests (
    project_id uuid NOT NULL REFERENCES projects(id),
    event_id uuid NOT NULL,
    request_hash char(64) NOT NULL CHECK (request_hash ~ '^[0-9a-f]{64}$'),
    response jsonb NOT NULL,
    principal text NOT NULL,
    PRIMARY KEY (project_id, event_id)
);

CREATE OR REPLACE FUNCTION reject_append_only_mutation()
RETURNS trigger
LANGUAGE plpgsql
AS $$
BEGIN
    RAISE EXCEPTION 'table % is append-only; % is forbidden', TG_TABLE_NAME, TG_OP
        USING ERRCODE = '55000';
    RETURN NULL;
END;
$$;

DO $$
DECLARE
    target_table text;
BEGIN
    FOREACH target_table IN ARRAY ARRAY[
        'import_snapshots',
        'contributions',
        'evidence_records',
        'discovery_revisions',
        'revision_evidence',
        'discovery_provenance',
        'supersessions',
        'discovery_reviews',
        'discovery_conflicts',
        'change_events',
        'ingest_requests'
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
