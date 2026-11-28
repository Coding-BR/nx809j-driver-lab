ALTER TABLE import_snapshots
    ADD COLUMN IF NOT EXISTS kernel_version text NOT NULL DEFAULT 'unknown',
    ADD COLUMN IF NOT EXISTS kernel_source_root text NOT NULL DEFAULT 'not supplied',
    ADD COLUMN IF NOT EXISTS kernel_source_status text NOT NULL DEFAULT 'NOT_CAPTURED',
    ADD COLUMN IF NOT EXISTS kernel_source_manifest_sha256 char(64),
    ADD COLUMN IF NOT EXISTS kernel_manifest_file_count integer NOT NULL DEFAULT 0 CHECK (kernel_manifest_file_count >= 0),
    ADD COLUMN IF NOT EXISTS kernel_board_file_count integer NOT NULL DEFAULT 0 CHECK (kernel_board_file_count >= 0);
