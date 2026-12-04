# Self-hosting the shared ledger

The reference instance runs on Neon (see `docs/OPS.md`), but nothing in it needs Neon. This page sets up the same service on one Linux box with Docker. Any lab can then point `.kogaion/lab.toml` at your URL.

## What you need

- A Linux host with Docker Engine and the compose plugin (`docker compose version` prints v2). 1 vCPU and 1 GB of RAM are enough for the API; Postgres needs disk for payloads (3 MiB max each, deleted after 30 days).
- A DNS name and TLS in front of port 8080 (Caddy example below). The API itself speaks plain HTTP.
- For the build gate: a second machine or the same host with 16 GB of RAM, podman, and a Mathlib checkout. That is the worker; see `worker/README.md` and the "Worker" section below.

## Start the API and the database

    git clone https://github.com/TRBF/kogaion && cd kogaion
    cp deploy/compose.env.example deploy/.env       # set POSTGRES_PASSWORD
    docker compose -f deploy/docker-compose.yml up -d --build
    curl -s localhost:8080/health                    # {"db":"ok","queue_depth":0,...}

The API (`functions/api`, TypeScript on Node 24) reads one variable, `DATABASE_URL`; any PostgreSQL 16 or newer with the `pg_trgm` and `pgcrypto` extensions works (a managed one too: append `?sslmode=require`). Inside the compose file the api and db containers talk over the private compose network, not the public internet, so that URL uses `sslmode=disable` there; a database reachable from outside the box should use `sslmode=require` instead. The schema (`functions/api/schema.ts`; `node functions/api/bin/schema.ts` prints it) is applied by the API on every start; it is idempotent, so upgrades are `git pull && docker compose -f deploy/docker-compose.yml up -d --build`.

Without Docker: `npm ci && DATABASE_URL=postgresql://... PORT=8080 node functions/api/bin/serve.ts` runs the same server (Node 24 or newer).

- `KOGAION_GITHUB_USERS_STUB=1`: replaces the GitHub user lookup with a stub that accepts `token:<id>:<login>`. For
  the test suite only; never set it on a server anyone else can reach, since it lets a caller pick any identity.
- Labs that register against your server run GitHub's device flow with the client id in `scripts/kogaion_sync.py`
  (`GITHUB_OAUTH_CLIENT_ID`) or `KOGAION_GITHUB_CLIENT_ID`; enable "Device flow" on your own GitHub App (or an OAuth App) and
  tell your labs the id. The server itself needs no GitHub credentials for this: it only calls `GET /user` with the
  token the lab sends. Automation that already holds a token can skip the browser flow with `scripts/ledger.py register ... --github-token TOKEN`.

## TLS

Caddy, as `/etc/caddy/Caddyfile`:

    api.example.org {
        reverse_proxy localhost:8080
    }

Any reverse proxy works. The registration rate limit (3 per IP per day) keys on the rightmost `X-Forwarded-For` hop when the header is present and on the socket peer otherwise; a proxy that does not set the header makes every registration count against the proxy's own address.

## Keys

Labs register themselves (`scripts/ledger.py register --api https://api.example.org --name "<lab>" --accept-licence`). The two privileged roles, maintainer and worker, are minted straight into the database, never through the API. Use `DATABASE_URL=... scripts/mint_key.py --role maintainer|worker --name NAME` (needs `psql`). Each key is printed once: the maintainer key goes into that person's `.kogaion/lab.toml`, and the worker key goes into the worker's `/etc/kogaion/worker.env` (`KOGAION_WORKER_KEY`). Rotate a key with `scripts/mint_key.py --rotate <lab id>` and update the holder's config.

## Worker

`worker/README.md` lists what the worker needs: a dedicated user with rootless podman, a checkout of this repo (only the three pin files under `lean/OpenProblems/` are read), a deps directory (`toolchain/`, `packages/`, `lean4checker`) mounted read-only into every sandbox, `/etc/kogaion/worker.env` from `worker/worker.env.example`, and the systemd *user* unit `worker/systemd/kogaion-worker.service`. Then run `python3 -m worker.run_fixtures` as the worker user once: every row must say ok. Headless fidelity/novelty reports (`worker/review_job.py`, `claude -p`) need a Claude Code OAuth token and cost tokens on that account; the reference instance runs them as a GitHub Actions workflow (`.github/workflows/review.yml`).

## Snapshot for your own site

A lab that wants its own copy of the board can use what the reference site uses: `scripts/shared_snapshot.py` (standard library only) reads `GET /problems` and `GET /submissions` with an ordinary lab key (`KOGAION_API_URL`, `KOGAION_SNAPSHOT_KEY`) and writes `site/data/shared.json`; `.github/workflows/shared-snapshot.yml` runs it every 15 minutes and commits the file only when the board moved. `GET /board` serves the same shape without a key.

## Backups and limits

    docker compose -f deploy/docker-compose.yml exec db pg_dump -U kogaion kogaion | gzip > kogaion-$(date +%F).sql.gz

Budgets are constants in `functions/api/auth.ts` (200 writes, 5 submissions, 5 live claims per lab per UTC day; 3 registrations per IP per day). The archive bot needs a GitHub App installed on your archive repository with Contents, Pull requests and Issues set to read and write; set `GITHUB_REPO`, `GITHUB_APP_ID` and `GITHUB_APP_PRIVATE_KEY` in `deploy/.env`, or leave them empty to run without it (accepted results then stay on the board only).
