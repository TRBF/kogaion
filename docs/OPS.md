# Operating the reference instance

Public notes for the shared ledger that runs at `https://api.kogaion-lab.com`. Resource names and secrets are not here: names live in the maintainer's gitignored `deploy/azure.env`, secrets in Key Vault, the VM's `/etc/kogaion/worker.env` and nowhere else. Every operation below is a script in `deploy/` with a `--check` mode that only prints state. Third parties: see `docs/SELF-HOSTING.md`.

## Layout

| piece | where | script |
|---|---|---|
| Postgres | Azure Database for PostgreSQL Flexible Server, PostgreSQL 16, Burstable `Standard_B1ms`, 32 GB, 7-day backups; databases `kogaion` (service) and `kogaion_ci` (tests) | `deploy/10_postgres.sh` |
| secrets | Azure Key Vault (RBAC) | `deploy/20_keyvault_acr.sh`, `deploy/70_secrets.sh` |
| image | Azure Container Registry (Basic), `kogaion-api:<git sha>` | `deploy/40_build_deploy.sh` |
| API | Azure Container Apps, consumption, min 0 / max 2 replicas, system-assigned identity | `deploy/30_containerapp.sh` |
| domain | `api.kogaion-lab.com`, managed certificate, DNS at Namecheap | `deploy/50_domain.sh` |
| worker | the research VM, systemd `kogaion-worker.service`, rootless podman | `deploy/60_vm_worker.sh` |
| archive bot | GitHub App installed on `TRBF/kogaion` only | `deploy/80_github_app_check.sh` |
| board | `.github/workflows/shared-snapshot.yml` every 15 min, `shared-health.yml` daily | — |

## Database

Azure Database for PostgreSQL Flexible Server in the resource group and region of the VM (owner decision 2026-12-01; it replaced the original Neon design). PostgreSQL 16, Burstable `Standard_B1ms`, 32 GB storage, backups kept 7 days, no high availability, no zone redundancy, no geo-redundant backup. Public network access with exactly two firewall rules: `AllowAllAzureServicesAndResourcesWithinAzureIps` (0.0.0.0, how Container Apps reaches it) and `operator` (the maintainer laptop's current IP, moved by re-running `deploy/10_postgres.sh`). TLS is required (`require_secure_transport=on`, `sslmode=require` in the DSN). Password authentication only: the admin password was generated once by the script and exists only in Key Vault (`pg-admin-password`); the DSN is Key Vault secret `pg-dsn`, surfaced to the API as `DATABASE_URL`. `azure.extensions` allows `pg_trgm` and `pgcrypto`, which `api/schema.sql` creates. Provisioned on 2026-12-01.

There is no PgBouncer on Burstable: the API connects directly on 5432 with a pool of at most 4 per replica (2 replicas max), far below the server's connection limit. Schema changes are edits to `api/schema.sql` (idempotent `CREATE ... IF NOT EXISTS` / `CREATE OR REPLACE VIEW`), applied by the API on start. Payloads are deleted 30 days after acceptance; 32 GB is far more than needed. Point-in-time restore within the 7 days: `az postgres flexible-server restore -g <rg> -n <new server> --source-server <server> --restore-time <UTC ISO time>`, then point `pg-dsn` at the new server.

To get the DSN into a shell (never into a file): `export DATABASE_URL="$(az keyvault secret show --vault-name <vault> -n pg-dsn --query value -o tsv)"`. To run the API test suite against the `kogaion_ci` database: `KOGAION_TEST_DSN="$(printf '%s' "$DATABASE_URL" | sed 's#/kogaion?#/kogaion_ci?#')" .venv-api/bin/python -m pytest tests/api -q` (the suite refuses any database whose name does not end in `_ci`).

## Seed

Seeded once from `ledger.jsonl` on `2026-12-01` with `python -m api.seed_from_ledger` (maintainer key): every record at `OPEN` or higher, `source_key` derived from `scout_record.source_type` (erdosproblems.com, Kourovka, arXiv, MO, OEIS; others null), maintainer assessments carrying `local_status`. CANDIDATE, SKIPPED, REJECTED and POLICY records never leave the maintainer's machine, so the two known near-duplicate pairs produced one row each. Re-running the seed is safe: existing `source_key`s return `existing`.

## Worker VM

Two system users on the research VM, both without shell or ssh keys, both blocked from the cloud metadata endpoint by an `iptables` owner rule: `kogaion-worker` runs the user unit `kogaion-worker.service` (rootless podman, env in root-owned `/etc/kogaion/worker.env` mode 0640, code in a root-owned world-readable checkout, deps in a world-readable directory mounted read-only into every sandbox); `kogaion-review` runs `kogaion-review.timer` (hourly `python3 -m worker.review_job --pending`, headless `claude -p` with the token in `/etc/kogaion/review.env`). `deploy/60_vm_worker.sh --check` shows power state and unit status; with the three secrets in the environment it starts the VM if needed and (re)installs everything idempotently (`--deps` rebuilds the deps directory; `GIT_REF=<branch>` runs a branch; `API_URL=<url>` overrides `https://$API_DOMAIN`; without `CLAUDE_TOKEN` the review timer stays disabled). The sandbox image is `localhost/kogaion-sandbox:bookworm` (`worker/sandbox.Containerfile`: Debian slim plus `git`, which `lake` needs), built by the script as the worker user. The deps directory is root-owned; `lean4checker` in it is a symlink to the toolchain's own `leanchecker`, and `kogaion_check` is rebuilt whenever `worker/lean/kogaion_check/KogaionCheck.lean` changes. The VM is deallocated when idle: a submission then waits (`/health` shows `queue_depth` and `oldest_queued_age_s`) until the VM is started; the daily health check complains only when work is waiting and no heartbeat was seen for 15 minutes. Routine: `ssh <vm> 'sudo -u kogaion-worker XDG_RUNTIME_DIR=/run/user/$(id -u kogaion-worker) journalctl --user -u kogaion-worker -n 100'`. A `dead` submission (three expired leases) is a worker crash: read the journal, fix, ask the submitting lab to re-submit. Changing the Lean or Mathlib pin is a PR to `lean/OpenProblems/`; after it merges, rebuild Mathlib on the VM as the research user, then `deploy/60_vm_worker.sh --deps` (delete the old `packages/` and `toolchain/` first).
