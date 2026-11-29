# VPS deployment: RedMagic Driver Lab

The `docker-compose.vps.yml` profile deploys the Hub and PostgreSQL behind the existing Coolify Traefik proxy.

## Production boundaries

- The Hub is routed at `https://redmagic.idealcreative.com.br`; HTTP redirects to HTTPS.
- PostgreSQL is attached only to the internal `nx809j-redmagic-data` network and has no published port.
- The public profile sets `LAB_ENABLE_MCP=false`. Public REST endpoints are read-only; the signed MCP write endpoint remains unavailable until memberships, key revocation, moderation, request limits, and isolation checks are implemented.
- The database password belongs only in the server-side `/home/ubuntu/nx809j-driver-lab-redmagic/.env` file with mode `0640` and group `ubuntu`. The Compose stack mounts that file read-only; the Hub reads it through a secret-file path, and the Postgres entrypoint extracts the password at startup. Never put it in Coolify variables, Git, or a deployment archive.
- `data/legacy-import.json` is a metadata-only baseline snapshot stored outside Git at `/home/ubuntu/nx809j-driver-lab-redmagic/data/legacy-import.json`. The production bind mount keeps that source available when Coolify checks out the public repository into a separate directory. The imported source reports an unclean legacy worktree; that status remains visible in the Hub.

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

## Verify after deployment

```sh
curl --fail https://redmagic.idealcreative.com.br/healthz
curl --fail https://redmagic.idealcreative.com.br/v1/overview
```

Confirm that `/mcp` returns HTTP 503 in this public profile, the database has no host port, and the Hub container is attached to `coolify` and `nx809j-redmagic-data` only.
