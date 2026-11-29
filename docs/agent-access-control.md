# Agent key access control

Public MCP write calls require a valid ECDSA P-256 signature over the exact payload. The Hub derives the contributor identity from the SHA-256 fingerprint of the SPKI key. A first accepted write creates append-only `registered` and `contributor/granted` events. The registration is pending review; trust remains zero.

The Hub applies a sliding limit of 120 MCP HTTP requests per minute per client/proxy partition. Per signing key, it accepts up to 20 writes per minute, 100 per day, and 200 MiB of submitted payload per day. Each evidence object is capped at 20 MiB. Requests rejected by the MCP HTTP limiter return 429; per-key limits are reported as MCP tool errors.

## Revoke a key over SSH

Use the PostgreSQL service on the server while connected through SSH. Keep the server `.env` private. Get the fingerprint from the contributor ID (`key:<64 lowercase hex characters>`), then insert a revocation event using the actual project UUID:

```sql
INSERT INTO agent_key_events (
    project_id, event_id, fingerprint, public_key_spki, event_type, actor_id, reason)
SELECT
    '00000000-0000-0000-0000-000000000809',
    gen_random_uuid(),
    fingerprint,
    public_key_spki,
    'revoked',
    'administrator:ssh',
    'Describe the moderation decision.'
FROM agent_key_events
WHERE project_id = '00000000-0000-0000-0000-000000000809'
  AND fingerprint = 'REPLACE_WITH_64_HEX_FINGERPRINT'
ORDER BY created_at DESC, event_id DESC
LIMIT 1;
```

Append a membership revocation in the same administrative transaction:

```sql
INSERT INTO agent_membership_events (
    project_id, event_id, fingerprint, role, action, actor_id, reason)
VALUES (
    '00000000-0000-0000-0000-000000000809',
    gen_random_uuid(),
    'REPLACE_WITH_64_HEX_FINGERPRINT',
    'contributor',
    'revoked',
    'administrator:ssh',
    'Key revoked.'
);
```

Key and membership tables are append-only. Do not update or delete prior events. The newest key event controls write access. A reinstatement requires a new `reinstated` event and an audited owner decision.

## Reviewer membership

The schema records `contributor`, `reviewer`, and `administrator` membership events. Reviewer grants and revocations must be appended by an administrator through SSH/SQL after checking the human or agent identity outside this public MCP. The public MCP currently has no review or promotion tools. Any future review tool must verify an active reviewer membership and write an append-only review decision; it must not infer a reviewer from a submitted payload.

New public observations remain `pending_review` at trust level 0. Hashes and signatures establish payload integrity and key authorship, not factual accuracy.
