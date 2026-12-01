# kogaion shared ledger API

A small FastAPI service that labs talk to for the shared research ledger:
registering labs, posting problems/claims/events, and submitting verification
work to a worker queue.

It runs against any PostgreSQL 16 server with the `pg_trgm` and `pgcrypto`
extensions available, and reads its connection string from the `DATABASE_URL`
environment variable (the old name `NEON_DSN` is still accepted for one release
and logs a deprecation warning). The reference instance uses Azure Database for
PostgreSQL Flexible Server; nothing in the code depends on it. See
`.env.example` for the variable names (no values are committed).

## Run the tests

Needs the Postgres server binaries (`initdb`, `pg_ctl`) on the `PATH`; the
test suite starts a throwaway cluster itself.

```bash
.venv-api/bin/python -m pytest tests/api -q
```

## Run it locally

Point it at any reachable Postgres instance:

```bash
DATABASE_URL=postgresql://kog@127.0.0.1:5432/postgres .venv-api/bin/uvicorn api.app:app --factory --port 8080
```

On startup the app runs `api/schema.sql` against that database (safe to
re-run; everything is `CREATE ... IF NOT EXISTS`).

## Build the image

```bash
docker build -f api/Dockerfile -t kogaion-api .
```

The container reads `DATABASE_URL` from its environment and serves on port 8080. A local `api/.env` is ignored by git and by the image build; keep real values out of the repo.
