CREATE TABLE IF NOT EXISTS projects (
    id uuid PRIMARY KEY,
    slug text NOT NULL UNIQUE,
    name text NOT NULL,
    next_seq bigint NOT NULL DEFAULT 0 CHECK (next_seq >= 0)
);

INSERT INTO projects (id, slug, name)
VALUES ('00000000-0000-0000-0000-000000000809', 'nx809j', 'NX809J Driver Lab')
ON CONFLICT (id) DO NOTHING;

CREATE TABLE IF NOT EXISTS import_snapshots (
    snapshot_id uuid PRIMARY KEY,
    source_repo text NOT NULL,
    source_head text NOT NULL,
    source_worktree_clean boolean NOT NULL,
    dirty_item_count integer NOT NULL CHECK (dirty_item_count >= 0),
    source_manifest_sha256 char(64) NOT NULL,
    imported_at timestamptz NOT NULL,
    inventory_module_count integer NOT NULL CHECK (inventory_module_count >= 0),
    mapped_driver_count integer NOT NULL CHECK (mapped_driver_count >= 0),
    mapped_function_count integer NOT NULL CHECK (mapped_function_count >= 0),
    source_status text NOT NULL
);

CREATE TABLE IF NOT EXISTS driver_inventory (
    snapshot_id uuid NOT NULL REFERENCES import_snapshots(snapshot_id),
    module_name text NOT NULL,
    display_name text NOT NULL,
    category text NOT NULL,
    path text NOT NULL,
    sha256 char(64),
    size_bytes bigint CHECK (size_bytes IS NULL OR size_bytes >= 0),
    has_reconstruction_map boolean NOT NULL,
    reconstruction_state text NOT NULL,
    hardware_validation text NOT NULL,
    independent_review text NOT NULL,
    semantic_equivalence text NOT NULL,
    function_count integer NOT NULL DEFAULT 0 CHECK (function_count >= 0),
    offline_exact_count integer NOT NULL DEFAULT 0 CHECK (offline_exact_count >= 0),
    deviation_count integer NOT NULL DEFAULT 0 CHECK (deviation_count >= 0),
    review_count integer NOT NULL DEFAULT 0 CHECK (review_count >= 0),
    stock_sha256 char(64),
    candidate_sha256 char(64),
    map_sha256 char(64),
    source_updated_at timestamptz,
    needs_reconciliation boolean NOT NULL DEFAULT true,
    PRIMARY KEY (snapshot_id, module_name)
);

CREATE INDEX IF NOT EXISTS driver_inventory_name_idx ON driver_inventory (module_name);
CREATE INDEX IF NOT EXISTS driver_inventory_category_idx ON driver_inventory (snapshot_id, category);

CREATE TABLE IF NOT EXISTS function_maps (
    snapshot_id uuid NOT NULL,
    module_name text NOT NULL,
    function_key text NOT NULL,
    stock_function text,
    source_file text,
    source_function text,
    stock_entry text,
    status text NOT NULL,
    semantic_equivalence text,
    independent_review text,
    attestation text,
    evidence jsonb NOT NULL DEFAULT '[]'::jsonb,
    PRIMARY KEY (snapshot_id, module_name, function_key),
    FOREIGN KEY (snapshot_id, module_name)
        REFERENCES driver_inventory(snapshot_id, module_name)
);

CREATE INDEX IF NOT EXISTS function_maps_lookup_idx ON function_maps (snapshot_id, module_name, status);

CREATE TABLE IF NOT EXISTS contributions (
    event_id uuid PRIMARY KEY,
    project_id uuid NOT NULL REFERENCES projects(id),
    snapshot_id uuid NOT NULL REFERENCES import_snapshots(snapshot_id),
    module_name text NOT NULL,
    function_key text,
    author_id text NOT NULL,
    display_name text NOT NULL,
    kind text NOT NULL,
    claim text NOT NULL,
    evidence_refs jsonb NOT NULL DEFAULT '[]'::jsonb,
    artifact_sha256 char(64),
    tool text,
    tool_version text,
    observed_at timestamptz,
    received_at timestamptz NOT NULL DEFAULT now(),
    review_status text NOT NULL DEFAULT 'pending_review',
    trust_level smallint NOT NULL DEFAULT 0 CHECK (trust_level BETWEEN 0 AND 4),
    request_hash char(64) NOT NULL,
    seq bigint NOT NULL
);

CREATE INDEX IF NOT EXISTS contributions_module_idx ON contributions (module_name, received_at DESC);
CREATE INDEX IF NOT EXISTS contributions_author_idx ON contributions (author_id, received_at DESC);

CREATE TABLE IF NOT EXISTS change_events (
    project_id uuid NOT NULL REFERENCES projects(id),
    seq bigint NOT NULL,
    event_type text NOT NULL,
    ref_id uuid NOT NULL,
    created_at timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (project_id, seq)
);
