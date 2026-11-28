ALTER TABLE evidence_records
    ADD COLUMN IF NOT EXISTS signature_algorithm text,
    ADD COLUMN IF NOT EXISTS signing_public_key text,
    ADD COLUMN IF NOT EXISTS signature text,
    ADD COLUMN IF NOT EXISTS signed_payload_sha256 char(64),
    ADD COLUMN IF NOT EXISTS signed_payload text;

ALTER TABLE contributions
    ADD COLUMN IF NOT EXISTS signature_algorithm text,
    ADD COLUMN IF NOT EXISTS signing_public_key text,
    ADD COLUMN IF NOT EXISTS signature text,
    ADD COLUMN IF NOT EXISTS signed_payload_sha256 char(64),
    ADD COLUMN IF NOT EXISTS signed_payload text;

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint
        WHERE conrelid = 'public.evidence_records'::regclass
          AND conname = 'evidence_records_signature_bundle_check'
    ) THEN
        ALTER TABLE evidence_records
            ADD CONSTRAINT evidence_records_signature_bundle_check CHECK (
                (signature_algorithm IS NULL AND signing_public_key IS NULL AND signature IS NULL
                 AND signed_payload_sha256 IS NULL AND signed_payload IS NULL)
                OR
                (signature_algorithm IS NOT NULL AND signature_algorithm = 'ECDSA-P256-SHA256-DER'
                 AND signing_public_key IS NOT NULL AND length(signing_public_key) BETWEEN 1 AND 1024
                 AND signature IS NOT NULL AND length(signature) BETWEEN 1 AND 256
                 AND signed_payload_sha256 IS NOT NULL AND signed_payload_sha256 ~ '^[0-9a-f]{64}$'
                 AND signed_payload IS NOT NULL AND octet_length(signed_payload) BETWEEN 1 AND 65536)
            );
    END IF;

    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint
        WHERE conrelid = 'public.contributions'::regclass
          AND conname = 'contributions_signature_bundle_check'
    ) THEN
        ALTER TABLE contributions
            ADD CONSTRAINT contributions_signature_bundle_check CHECK (
                (signature_algorithm IS NULL AND signing_public_key IS NULL AND signature IS NULL
                 AND signed_payload_sha256 IS NULL AND signed_payload IS NULL)
                OR
                (signature_algorithm IS NOT NULL AND signature_algorithm = 'ECDSA-P256-SHA256-DER'
                 AND signing_public_key IS NOT NULL AND length(signing_public_key) BETWEEN 1 AND 1024
                 AND signature IS NOT NULL AND length(signature) BETWEEN 1 AND 256
                 AND signed_payload_sha256 IS NOT NULL AND signed_payload_sha256 ~ '^[0-9a-f]{64}$'
                 AND signed_payload IS NOT NULL AND octet_length(signed_payload) BETWEEN 1 AND 65536)
            );
    END IF;
END;
$$;
