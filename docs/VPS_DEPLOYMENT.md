# VPS deployment: RedMagic Driver Lab

The `docker-compose.vps.yml` profile deploys the Hub and PostgreSQL behind the existing Coolify Traefik proxy.

## Production boundaries

- The Hub is routed at `https://redmagic.idealcreative.com.br`; HTTP redirects to HTTPS.
- PostgreSQL is attached only to the internal `nx809j-redmagic-data` network and has no published port.
- The production Coolify profile (`docker-compose.coolify.yml`) sets `LAB_ENABLE_MCP=true`. Public REST endpoints remain read-only; MCP accepts signed `register_agent_presence`, `register_evidence`, and `submit_discovery` calls with ECDSA P-256, HTTP and per-key limits, private evidence storage, and append-only records. Presence contains client identity/version only and does not count as a contribution. New discoveries stay pending at trust level 0. The Hub exposes no ADB, root, build, or deployment command; phone commands remain local to each contributor's desktop MCP. See [`agent-access-control.md`](agent-access-control.md).
- The older standalone profile (`docker-compose.vps.yml`) keeps `LAB_ENABLE_MCP=false`. Do not infer the Coolify production setting from that separate profile.
- The database password belongs only in the server-side `/home/ubuntu/nx809j-driver-lab-redmagic/.env` file with mode `0640` and group `ubuntu`. The Compose stack mounts that file read-only; the Hub reads it through a secret-file path, and the Postgres entrypoint extracts the password at startup. Never put it in Coolify variables, Git, or a deployment archive.
- `data/legacy-import.json` is a metadata-only snapshot stored outside Git at `/home/ubuntu/nx809j-driver-lab-redmagic/data/legacy-import.json`. The production bind mount keeps it available when Coolify checks out the public Hub repository into a separate directory. `source_head` and `source_manifest_sha256` pin the exact source data; generate production snapshots from a full Git commit with `tools/import_legacy.py --source-ref <full-git-commit>` so an unrelated dirty checkout cannot enter the import.

## Deploy from the repository directory

Create a server-only `.env` with a randomly generated URL-safe password. Keep it owned by `ubuntu:ubuntu` and mode `0640` so only the `ubuntu` account/group and the Hub's matching supplementary group can read it. Put the audited `legacy-import.json` in `data/`, then run:

```sh
docker compose -f docker-compose.vps.yml config --quiet
docker compose -f docker-compose.vps.yml up --build -d
docker compose -f docker-compose.vps.yml ps
```

The `coolify` Docker network and Traefik entrypoints `http` and `https` must already exist. The current server proxy uses the `letsencrypt` certificate resolver with Cloudflare DNS validation.

## Coolify deployment from the public repository

Create a Git-based Docker Compose application in the `NX809J Driver Lab` project and `production` environment with:

- Public repository: `https://github.com/Coding-BR/nx809j-driver-lab`
- Branch: `main`
- Docker Compose location: `/docker-compose.coolify.yml`
- Compose deployment mode: `Raw (deploy file as-is)`
- No database password variable in Coolify; the Compose file reads the existing server-only `.env` file through a read-only secret mount.

This Coolify-specific Compose file deploys only the Hub. PostgreSQL remains the existing service on `nx809j-redmagic-data`; the Hub resolves it as `db` and reuses the existing `nx809j-redmagic-evidence` volume. Coolify supplies its own tracking labels, while the Compose file owns the Traefik labels because raw mode leaves proxy configuration to the file. Keep Traefik labels in list form: Coolify appends its labels during generation, and mixing a YAML label map with its list can produce invalid numeric label keys. Do not start the PostgreSQL service from `docker-compose.vps.yml` through this Coolify resource: Coolify assigns its own Compose project name, and starting another database would attach a second PostgreSQL process to the live data volume. Do not run `docker compose down -v` during adoption. The `data/legacy-import.json` file is intentionally excluded from Git and remains at the server path mounted above.

The older standalone deployment uses `docker-compose.vps.yml` to create both Hub and PostgreSQL. Once the Hub is healthy in Coolify, remove only the old standalone Hub container. Keep the existing database container, PostgreSQL volume, evidence volume, internal network, server `.env`, and metadata snapshot.

The custom host name and HTTP-to-HTTPS redirect are provided by the Compose Traefik labels. Do not add a second Coolify-managed domain route for the same host while using raw mode.

## Snapshot age and source freshness

The dashboard shows the import date and time alongside the source commit and
worktree state. Snapshot IDs are derived from the source and kernel manifests;
regenerating unchanged inputs yields the same ID, and the database preserves
that snapshot as immutable history. An older import timestamp alone does not
mean the source changed. Compare the snapshot manifest hash with a newly
generated local metadata import before deciding to publish another snapshot.

The importer reads the official tree without changing it and copies metadata
only. Use an explicit, published source commit for the legacy maps; never mark
uncommitted changes as a clean snapshot. Snapshot IDs are append-only, so new
content creates a new row while old snapshots remain queryable.

Generate the server metadata file from a pinned public commit:

```sh
python tools/import_legacy.py \
  --repo-root <legacy-driver-git-checkout> \
  --kernel-root <official-kernel-source-tree> \
  --source-ref <full-git-commit> \
  --output data/legacy-import.json
```

## Verify after deployment

```sh
curl --fail https://redmagic.idealcreative.com.br/healthz
curl --fail https://redmagic.idealcreative.com.br/v1/overview
```

Confirm that `/mcp` returns HTTP 503 in this public profile, the database has no host port, and the Hub container is attached to `coolify` and `nx809j-redmagic-data` only.
