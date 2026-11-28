ALTER TABLE function_maps
    ADD COLUMN IF NOT EXISTS subject_id uuid;

UPDATE function_maps f
SET subject_id = md5(
        COALESCE(NULLIF(d.stock_sha256, ''), NULLIF(d.sha256, ''), '') || ':' ||
        f.module_name || ':' || COALESCE(NULLIF(f.stock_entry, ''), f.function_key)
    )::uuid
FROM driver_inventory d
WHERE d.snapshot_id = f.snapshot_id
  AND d.module_name = f.module_name
  AND f.subject_id IS NULL;

ALTER TABLE function_maps
    ALTER COLUMN subject_id SET NOT NULL;

CREATE UNIQUE INDEX IF NOT EXISTS function_maps_subject_idx
    ON function_maps (snapshot_id, subject_id);

ALTER TABLE contributions
    ADD COLUMN IF NOT EXISTS schema_version smallint NOT NULL DEFAULT 1,
    ADD COLUMN IF NOT EXISTS subject_kind text NOT NULL DEFAULT 'function',
    ADD COLUMN IF NOT EXISTS subject_id uuid,
    ADD COLUMN IF NOT EXISTS predicate text NOT NULL DEFAULT 'legacy_unspecified',
    ADD COLUMN IF NOT EXISTS value jsonb NOT NULL DEFAULT 'null'::jsonb,
    ADD COLUMN IF NOT EXISTS run_id uuid,
    ADD COLUMN IF NOT EXISTS supersedes uuid REFERENCES contributions(event_id);

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint WHERE conname = 'contributions_function_subject_fk'
    ) THEN
        ALTER TABLE contributions
            ADD CONSTRAINT contributions_function_subject_fk
            FOREIGN KEY (snapshot_id, subject_id)
            REFERENCES function_maps (snapshot_id, subject_id);
    END IF;
END $$;

CREATE TABLE IF NOT EXISTS evidence_records (
    project_id uuid NOT NULL REFERENCES projects(id),
    evidence_id uuid NOT NULL,
    artifact_sha256 char(64) NOT NULL CHECK (artifact_sha256 ~ '^[0-9a-f]{64}$'),
    sha256 char(64) NOT NULL CHECK (sha256 ~ '^[0-9a-f]{64}$'),
    object_key text NOT NULL,
    tool_name text NOT NULL,
    tool_version text NOT NULL,
    run_id uuid NOT NULL,
    observed_at timestamptz,
    author_id text NOT NULL,
    display_name text NOT NULL,
    request_hash char(64) NOT NULL,
    created_at timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (project_id, evidence_id)
);

ALTER TABLE evidence_records
    DROP CONSTRAINT IF EXISTS evidence_records_project_id_artifact_sha256_sha256_key;

CREATE INDEX IF NOT EXISTS evidence_records_artifact_idx
    ON evidence_records (project_id, artifact_sha256, created_at DESC);

CREATE INDEX IF NOT EXISTS contributions_subject_idx
    ON contributions (snapshot_id, subject_id, received_at DESC);
