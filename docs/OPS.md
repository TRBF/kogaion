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
| board | `GET /board` (public, cached 60 s) read live by the site's `/ledger/` page; `.github/workflows/shared-snapshot.yml` every 15 min for the committed fallback, `shared-health.yml` daily | — |

## Database

Azure Database for PostgreSQL Flexible Server in the resource group and region of the VM (owner decision 2026-12-01; it replaced the original Neon design). PostgreSQL 16, Burstable `Standard_B1ms`, 32 GB storage, backups kept 7 days, no high availability, no zone redundancy, no geo-redundant backup. Public network access with exactly two firewall rules: `AllowAllAzureServicesAndResourcesWithinAzureIps` (0.0.0.0, how Container Apps reaches it) and `operator` (the maintainer laptop's current IP, moved by re-running `deploy/10_postgres.sh`). TLS is required (`require_secure_transport=on`, `sslmode=require` in the DSN). Password authentication only: the admin password was generated once by the script and exists only in Key Vault (`pg-admin-password`); the DSN is Key Vault secret `pg-dsn`, surfaced to the API as `DATABASE_URL`. `azure.extensions` allows `pg_trgm` and `pgcrypto`, which `api/schema.sql` creates. Provisioned on 2026-12-01.

There is no PgBouncer on Burstable: the API connects directly on 5432 with a pool of at most 4 per replica (2 replicas max), far below the server's connection limit. Schema changes are edits to `api/schema.sql` (idempotent `CREATE ... IF NOT EXISTS` / `CREATE OR REPLACE VIEW`), applied by the API on start. Payloads are deleted 30 days after acceptance; 32 GB is far more than needed. Point-in-time restore within the 7 days: `az postgres flexible-server restore -g <rg> -n <new server> --source-server <server> --restore-time <UTC ISO time>`, then point `pg-dsn` at the new server.

To get the DSN into a shell (never into a file): `export DATABASE_URL="$(az keyvault secret show --vault-name <vault> -n pg-dsn --query value -o tsv)"`. To run the API test suite against the `kogaion_ci` database: `KOGAION_TEST_DSN="$(printf '%s' "$DATABASE_URL" | sed 's#/kogaion?#/kogaion_ci?#')" .venv-api/bin/python -m pytest tests/api -q` (the suite refuses any database whose name does not end in `_ci`).

## Seed

Seeded once from `ledger.jsonl` on `2026-12-01` with `python -m api.seed_from_ledger` (maintainer key): every record at `OPEN` or higher, `source_key` derived from `scout_record.source_type` (erdosproblems.com, Kourovka, arXiv, MO, OEIS; others null), maintainer assessments carrying `local_status`. CANDIDATE, SKIPPED, REJECTED and POLICY records never leave the maintainer's machine, so the two known near-duplicate pairs produced one row each. Re-running the seed is safe: existing `source_key`s return `existing`.

## Worker VM

Two system users on the research VM, both without shell or ssh keys, both blocked from the cloud metadata endpoint by an `iptables` owner rule: `kogaion-worker` runs the user unit `kogaion-worker.service` (rootless podman, env in root-owned `/etc/kogaion/worker.env` mode 0640, code in a root-owned world-readable checkout, deps in a world-readable directory mounted read-only into every sandbox); `kogaion-review` runs `kogaion-review.timer` (hourly `python3 -m worker.review_job --pending`, headless `claude -p` with the token in `/etc/kogaion/review.env`; the CLI lives in that user's `~/.local/bin`, which the unit puts on `PATH`). Both users' isolation is from each other and from submissions, not from the research user: `azureuser` (which runs the hunt) has passwordless sudo, so anything running as it can change the worker's code, deps and keys. The trust root is therefore the VM's ssh access plus the root-owned checkout and deps directory, not the research workload. `deploy/60_vm_worker.sh --check` shows power state and unit status; with the three secrets in the environment it starts the VM if needed and (re)installs everything idempotently (`--deps` rebuilds the deps directory; `GIT_REF=<branch>` runs a branch, and a checkout that cannot fast-forward stops the script; `API_URL=<url>` overrides `https://$API_DOMAIN`; without `CLAUDE_TOKEN` the review timer stays disabled). The env files travel through the VM's `/tmp` with mode 0600 and are moved into `/etc/kogaion` before the package install (the `/tmp` copies are removed on any exit, failures included). A re-run does not restart `kogaion-worker.service` while a sandbox container (`kogaion-<tag>`) is running, so a build in progress is never killed; it prints a note, and the restart is done by hand once the job is finished (the restart command is in the incident table). The sandbox image is `localhost/kogaion-sandbox:bookworm` (`worker/sandbox.Containerfile`: Debian slim plus `git`, which `lake` needs), built by the script as the worker user. The deps directory is root-owned; `lean4checker` in it is a symlink to the toolchain's own `leanchecker`, and `kogaion_check` is rebuilt whenever `worker/lean/kogaion_check/KogaionCheck.lean` changes. The VM is deallocated when idle: a submission then waits (`/health` shows `queue_depth` and `oldest_queued_age_s`) until the VM is started; the daily health check complains only when work is waiting and no heartbeat was seen for 15 minutes. Routine: `ssh <vm> 'sudo -u kogaion-worker XDG_RUNTIME_DIR=/run/user/$(id -u kogaion-worker) journalctl --user -u kogaion-worker -n 100'`. A `dead` submission (three expired leases) is a worker crash: read the journal, fix, ask the submitting lab to re-submit. Changing the Lean or Mathlib pin is a PR to `lean/OpenProblems/`; after it merges, rebuild Mathlib on the VM as the research user, then `deploy/60_vm_worker.sh --deps` (delete the old `packages/` and `toolchain/` first).

Scope (v1, spec Amendment 2026-12-01): the build gate accepts kernel-checked proofs only. A manifest with `bounded_computation: true` is rejected before the sandbox even starts; `native_decide` is never accepted either, because on current Lean it mints per-theorem axioms (`<thm>._native.native_decide.ax_*`) that a submission could declare itself. Both land on `fail:axioms`.

## Keys

Maintainer and worker keys are minted straight into the database, never through the API: `scripts/mint_key.py --role maintainer|worker --name NAME` against `DATABASE_URL` read from Key Vault (`pg-dsn`); the key is shown once. Store it with `deploy/70_secrets.sh <maintainer-key|worker-key>` (Key Vault secret names `maintainer-key` / `worker-key`); the worker picks up a new key the next time `deploy/60_vm_worker.sh` runs. Rotate either key with `scripts/mint_key.py --rotate <lab uuid>`, then store and re-run as above.

Lab-role bots — `review-bot` (headless `claude -p` fidelity/novelty reports) and `snapshot-bot` (the 15-minute board snapshot) — are not minted. They are ordinary labs, registered through `POST /labs` like any other lab and rotated through `POST /labs/rotate`. The snapshot key additionally lives in the repository secret `KOGAION_SNAPSHOT_KEY`, read by `.github/workflows/shared-snapshot.yml`.

## Deploying the API

`deploy/40_build_deploy.sh` builds `api/Dockerfile` in the cloud (`az acr build`, tag is the short git sha) and rolls the Container App to that image under a new revision `r<sha>-<HHMMSS>` (unique per deploy, so `IMAGE_TAG=<old sha> deploy/40_build_deploy.sh` is a rollback); nothing is built on the operator's machine. `deploy/30_containerapp.sh` is idempotent and safe to re-run at any time, in particular right after a new secret lands in Key Vault (for example the GitHub App id and private key): it wires any such secret in as a Key Vault-referenced environment variable. Re-running it does not pick up a changed *value* under an existing secret name on its own; that needs `az containerapp revision restart -g <rg> -n <app> --revision "$(az containerapp show -g <rg> -n <app> --query properties.latestRevisionName -o tsv)"`. The app runs consumption, min 0 / max 2 replicas; `DATABASE_URL` is always a Key Vault reference, never a plain value.

## Domain

`deploy/50_domain.sh` prints the CNAME (host `api`) and TXT (host `asuid.api`) records to create at the DNS host, waits for both to resolve, then adds the hostname to the Container App and binds the managed certificate. If it exits 4, the certificate is still issuing (can take up to 20 minutes); re-run the script, it changes nothing that is already done.

## GitHub App

`deploy/80_github_app_check.sh` verifies the archive bot's GitHub App end to end: that the id and private key stored in Key Vault (`github-app-id`, `github-app-private-key`) sign a token GitHub accepts, and that the installation on the repo carries the permissions the archive bot needs — Contents, Pull requests, and Issues, each read and write. If the App's login does not match the default `kogaion-archive-bot[bot]` (the App slug plus `[bot]`), set the repository variable `ARCHIVE_BOT_LOGIN` to the real one, or the merge workflow rejects every PR the bot opens as not-the-bot.

## Schedules

GitHub never delivered a single `schedule` event to this repository (checked 2026-12-02: crons correct, workflows active, zero
runs with event `schedule` since the first cron was added on 2026-11-30). The VM therefore dispatches the four scheduled
workflows itself through the `workflow_dispatch` API, on the same minutes as their crons: `kogaion-dispatch@<workflow>.timer`
system units (`worker/systemd/`), running `/usr/local/bin/kogaion-dispatch <workflow>.yml` as the unprivileged `kogaion-dispatch`
user with `/etc/kogaion/dispatch.env` (root-owned 0640). If GitHub's own schedules ever start working, both triggers coexist:
every scheduled workflow has a `concurrency` group, so a second run queues or is a no-op.

Setup once: create a fine-grained personal access token for the repository with the single permission *Actions: read and write*
(it dispatches runs, nothing else), store it with `deploy/70_secrets.sh github-dispatch-token < file`, then run
`deploy/65_vm_dispatch.sh`. Without the token the timers are installed but disabled. `deploy/65_vm_dispatch.sh --check` lists
the timers and the last dispatch results; on the VM, `journalctl -u 'kogaion-dispatch@*'`. When a cron in
`.github/workflows/*.yml` changes, change the matching timer too (`tests/test_deploy_scripts.py` keeps them in step).

## Daily surface

- `curl -s https://api.kogaion-lab.com/health` → `{db, queue_depth, oldest_queued_age_s, worker_last_seen_s}`; `/toolchain` → the pin the worker builds with.
- `scripts/ledger.py review <id>` with no verdict shows one submission's state and, when the build failed, the last 60 lines of its build log (the API's `build_log_tail`, the last 64 KiB).
- `scripts/ledger.py review --list` (maintainer) → submissions that passed the build and wait for a verdict. Each needs `worker/review_job.py <id>` on the VM, a read of the worker's checked statement (readable and raw forms, sha256, constant provenance) beside the source quote, then `scripts/ledger.py review <id> --fidelity ... --report ...` and `--novelty ... --citation ... --report ...`.
- Issues labelled `shared-ledger` are opened by the snapshot workflow (two consecutive failures) and the daily health workflow; close them when the cause is fixed, the workflows do not reopen a still-open one.
- `deploy/*.sh --check` for every piece; nothing in `--check` mode changes state.

## Rotation

| secret | how |
|---|---|
| lab key | the lab calls `POST /labs/rotate` (`scripts/ledger.py` has no command for it yet; `curl -X POST -H "Authorization: Bearer <old>" .../labs/rotate`) |
| maintainer / worker key | `scripts/mint_key.py --rotate <lab id>`, then `deploy/70_secrets.sh <maintainer-key|worker-key>`, `.kogaion/lab.toml` or `WORKER_KEY=... deploy/60_vm_worker.sh` |
| snapshot key | rotate as a lab key, then `gh secret set KOGAION_SNAPSHOT_KEY` and `deploy/70_secrets.sh snapshot-key` |
| review key / Claude token | rotate the `review-bot` lab key; `claude setup-token` for a new OAuth token; `REVIEW_KEY=... CLAUDE_TOKEN=... WORKER_KEY=... deploy/60_vm_worker.sh` rewrites both env files and restarts the units (the worker restart is skipped while a sandbox job runs; restart it by hand afterwards, or the old key stays in use) |
| Postgres admin password | `deploy/10_postgres.sh --rotate-password` (new password into Key Vault `pg-admin-password` first, then onto the server, then a new `pg-dsn`), then `az containerapp revision restart -g <rg> -n <app> --revision "$(az containerapp show -g <rg> -n <app> --query properties.latestRevisionName -o tsv)"` so the pool reconnects with the new secret; if the server update fails half-way, run `--rotate-password` again |
| GitHub App key | App settings > Private keys > Generate, `deploy/80_github_app_check.sh`, `deploy/70_secrets.sh github-app-private-key < new.pem`, `deploy/30_containerapp.sh`, delete the local file |

## Incidents

| symptom | what it means | action |
|---|---|---|
| health issue: unreachable or `db` not ok | Container App or the Flexible Server down | `az containerapp logs show ... --tail 200`; `az postgres flexible-server show -g <rg> -n <server> --query state` (must be `Ready`; `az postgres flexible-server start` if `Stopped`); `deploy/10_postgres.sh --check`; `deploy/40_build_deploy.sh --check` |
| `psql` or `mint_key.py` from the laptop times out | the laptop's public IP changed | `deploy/10_postgres.sh` (moves the `operator` firewall rule) |
| health issue: queue waiting, no heartbeat | VM deallocated or unit dead | `deploy/60_vm_worker.sh --check`; `az vm start`; on the VM `sudo -u kogaion-worker XDG_RUNTIME_DIR=/run/user/$(id -u kogaion-worker) systemctl --user restart kogaion-worker.service` (it is a user unit; plain `systemctl restart` does not find it) |
| submission `dead` | three leases expired (worker crash mid-build) | on the VM `sudo -u kogaion-worker XDG_RUNTIME_DIR=/run/user/$(id -u kogaion-worker) journalctl --user -u kogaion-worker -n 200`; fix; ask the lab to re-submit |
| snapshot issue | API failing for 30+ minutes | as the first row; the site keeps the last good board and shows "shared board stale" after 24 h |
| bot PR fails CI | payload outside the allowlist or ledger lint | read `scripts/check_archive_pr.py` output on the PR; add the label `veto`; the lab re-submits |
| bot PR `merge failed: merge conflict outside ledger.jsonl` in the archive-merge log | two submissions touched the same problem files | resolve by hand or add `veto`; conflicts in `ledger.jsonl` alone are merged automatically (union merge) |
| a lab misbehaves | spam, sybil keys | `POST /labs/{id}/disable` (maintainer key); registration is capped at 3 per IP per day |

## Cost (spec figures)

One Azure bill, covered by Sponsorship credits. Azure Database for PostgreSQL Flexible Server, Burstable `Standard_B1ms` with 32 GB storage and 7-day backups, about $15/month. Azure Container Registry Basic, about $5/month. Container Apps consumption inside the monthly free grant (180,000 vCPU-s, 360,000 GiB-s, 2 M requests), so about $0. Key Vault, cents. Log Analytics within the 5 GB/month free ingestion. Managed certificate free. The VM (already paid for the research workload) gains no inbound port and no extra cost from running the worker. GitHub Actions free on a public repo. Headless `claude -p` reviews cost Opus tokens on the owner's account at about 1 submission/day.
