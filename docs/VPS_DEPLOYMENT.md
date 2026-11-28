# VPS deployment: RedMagic Driver Lab

The `docker-compose.vps.yml` profile deploys the Hub and PostgreSQL behind the existing Coolify Traefik proxy.

## Production boundaries

- The Hub is routed at `https://redmagic.idealcreative.com.br`; HTTP redirects to HTTPS.
- PostgreSQL is attached only to the internal `nx809j-redmagic-data` network and has no published port.
- The public profile sets `LAB_ENABLE_MCP=false`. Public REST endpoints are read-only; the signed MCP write endpoint remains unavailable until memberships, key revocation, moderation, request limits, and isolation checks are implemented.
- The database password belongs only in the server-side `.env` file. Never commit it or include it in a deployment archive.
- `data/legacy-import.json` is a metadata-only baseline snapshot. The imported source reports an unclean legacy worktree; that status remains visible in the Hub.

## Deploy from the repository directory

Create a server-only `.env` with a randomly generated URL-safe password and mode `0600`. Put the audited `legacy-import.json` in `data/`, then run:

```sh
docker compose -f docker-compose.vps.yml config --quiet
docker compose -f docker-compose.vps.yml up --build -d
docker compose -f docker-compose.vps.yml ps
```

The `coolify` Docker network and Traefik entrypoints `http` and `https` must already exist. The current server proxy uses the `letsencrypt` certificate resolver with Cloudflare DNS validation.

## Verify after deployment

```sh
curl --fail https://redmagic.idealcreative.com.br/healthz
curl --fail https://redmagic.idealcreative.com.br/v1/overview
```

Confirm that `/mcp` returns HTTP 503 in this public profile, the database has no host port, and the Hub container is attached to `coolify` and `nx809j-redmagic-data` only.
