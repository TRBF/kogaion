# Operating the reference instance

Public notes for the shared ledger that runs at `https://api.kogaion-lab.com`. Everything online runs on one Neon project; the only machine is the worker (the build gate), which runs wherever a 16 GB Linux box with podman is available. Secrets are not here: they live in the functions' environments on Neon, in GitHub repository secrets, and in the maintainer's `.kogaion/lab.toml`. Third parties: see `docs/SELF-HOSTING.md`.

## Layout

| piece | where | defined in |
|---|---|---|
| Postgres | Neon project `kogaion` (Frankfurt, `aws-eu-central-1`), default branch `production`, PostgreSQL 18; databases `neondb` (service) and `kogaion_ci` (tests) | Neon console; `neon.ts` leaves branch settings alone |
| API | Neon Function `api` (`functions/api`), Node 24, one isolate per 2 GiB; `DATABASE_URL` injected by Neon (pooled) | `neon.ts`, `functions/api/index.ts` |
| domain | `api.kogaion-lab.com`, a custom domain of the `api` function (TLS by Neon), CNAME at Namecheap | `neon.ts` (`customDomains`) |
| schedules | Neon Function `cron` (`functions/cron`) with one schedule trigger per scheduled workflow, dispatching it through `workflow_dispatch` | `neon.ts` (`triggers`) |
| archive bot | inside the `api` function; GitHub App installed on `TRBF/kogaion` only | `functions/api/archive.ts`, function env |
| reviews | `.github/workflows/review.yml`, hourly, reports on the `review-reports` branch | repository secrets `KOGAION_REVIEW_KEY`, `CLAUDE_CODE_OAUTH_TOKEN` |
| worker | any Linux host with rootless podman, systemd user unit `kogaion-worker.service` | `worker/README.md` |
| board | `GET /board` (public, cached 60 s) read live by the site's `/ledger/` page; `shared-snapshot.yml` every 15 min for the committed fallback, `shared-health.yml` daily | — |

History: the first instance (2026-12-01) ran on Azure (Flexible Server, Container Apps, a VM for the worker and the schedule timers); the subscription ended on 2026-12-02 and the database was restored into the Neon project, which has held the data since. The API was ported from Python to TypeScript for Neon Functions on 2026-12-04; `tests/api` (the Python suite) is still the contract it is checked against.

## Tooling

The Neon CLI (`npm i -g neon`, `neon auth`) in a checkout linked to the project: `neon link --project-id <id> --no-env-pull` once (writes the gitignored `.neon`). Then:

- `neon status` / `neon config plan` — what `neon.ts` declares against what the branch has.
- `neon deploy` — apply `neon.ts`: bundle and deploy both functions, register the custom domain, create the triggers. Secrets set with `neon functions deploy ... --env` are kept (`onUndefined: "skip"`).
- `neon functions get api`, `neon functions list`, `neon functions domains list`, `neon triggers list`.
- `neon logs query --source function --service-name neon-function/api --since 1h` (and `neon-function/cron`); pipe through `grep -v 'invoke begin\|invoke end'` to see only the application's own lines.

## Database

Postgres on Neon: scale-to-zero compute, pooled connections (the function's injected `DATABASE_URL` goes through Neon's pooler; the API keeps at most 4 connections per isolate). Schema changes are edits to `functions/api/schema.ts` (idempotent `CREATE ... IF NOT EXISTS` / `CREATE OR REPLACE VIEW`), applied under an advisory lock by the first API isolate that starts after the text changed; the table `schema_applied` holds the sha256 of the applied version, and an isolate that finds its own hash there runs no DDL (the DDL's exclusive locks deadlock with requests in flight, issue #9). `node functions/api/bin/migrate.ts` applies it unconditionally. Payloads are deleted 30 days after acceptance. Point-in-time restore is Neon's branch restore within the project's history window (6 hours on the Free plan): restore into a new branch from the console or `neon branches`, then move the default branch or copy rows back.

To get a connection string into a shell (never into a file): `export DATABASE_URL="$(neon connection-string --database-name neondb)"`. To run the API contract suite against the `kogaion_ci` database: `KOGAION_TEST_DSN="$(neon connection-string --database-name kogaion_ci)" .venv-api/bin/python -m pytest tests/api -q` (the suite refuses any database whose name does not end in `_ci`).

## Seed

Seeded once from `ledger.jsonl` on `2026-12-01` with `scripts/seed_from_ledger.py` (maintainer key): every record at `OPEN` or higher, `source_key` derived from `scout_record.source_type` (erdosproblems.com, Kourovka, arXiv, MO, OEIS; others null), maintainer assessments carrying `local_status`. CANDIDATE, SKIPPED, REJECTED and POLICY records are not seeded. Re-running the seed is safe: existing `source_key`s return `existing`.

## Functions

`functions/api/index.ts` is the API: a Hono app, `pg` pool at module scope, schema migration awaited by every request, archive PRs run after the response through `waitUntil`. `functions/cron/index.ts` only dispatches workflows. Each function reads its configuration from its environment:

| function | variable | meaning |
|---|---|---|
| api, cron | `GITHUB_REPO` | `TRBF/kogaion` (set in `neon.ts`) |
| api | `GITHUB_APP_ID`, `GITHUB_APP_PRIVATE_KEY` | the archive bot's GitHub App (PEM, `\n` escapes allowed); unset: archive disabled, accepted results stay on the board |
| cron | `GITHUB_DISPATCH_TOKEN` | fine-grained PAT for the repository, single permission *Actions: read and write*; or the same `GITHUB_APP_*` pair when the App also has the Actions permission |

Set a secret once, then every `neon deploy` keeps it:

    neon functions deploy api  --src functions/api/index.ts  --env GITHUB_APP_ID=... --env "GITHUB_APP_PRIVATE_KEY=$(cat key.pem)"
    neon functions deploy cron --src functions/cron/index.ts --env GITHUB_DISPATCH_TOKEN=...

(`--env KEY=` deletes a key.) A redeploy can keep answering with the previous version for about a minute.

Runtime facts that matter here: 15-minute time to first byte (the API answers in milliseconds), 2 GiB memory, idle isolates are evicted (the board cache is per isolate and lasts 60 s anyway), no fixed outbound IP. Functions have no socket peer address; the registration rate limit uses the rightmost `X-Forwarded-For` hop set by Neon's ingress.

## Domain

`neon.ts` declares `api.kogaion-lab.com` on the `api` function; `neon deploy` registers it and `neon functions domains list` shows its `cname_target` and status. DNS at Namecheap: one CNAME, host `api`, pointing at that target. Neon issues the certificate once the CNAME resolves (`status` goes `pending` → `active`). The function's native `*.neon.tech` URL keeps working alongside the custom domain.

## Schedules

GitHub never delivered a single `schedule` event to this repository (checked 2026-12-02: crons correct, workflows active, zero runs with event `schedule`). The `cron` function stands in: one Neon schedule trigger per workflow, on the same minutes as its cron, POSTing to `/dispatch/<workflow>.yml`, which calls the `workflow_dispatch` API. Only workflows named in `WORKFLOWS` (`functions/cron/index.ts`) are dispatched, and only on calls carrying Neon's `X-Neon-Trigger-Invocation-Id` header. `tests/test_neon_config.py` keeps the trigger crons and the workflow crons in step: when a cron in `.github/workflows/*.yml` changes, change `neon.ts` too and run `neon deploy`. If GitHub's own schedules ever start working, both triggers coexist: every scheduled workflow has a `concurrency` group, so a second run queues or is a no-op.

Without a dispatch credential the function logs the attempt and answers 200 (`dispatched: false`) so Neon does not retry it for three days; a GitHub 5xx answers 503 with `Retry-After`, which Neon honours. `neon logs query --source function --service-name neon-function/cron --since 24h` shows every dispatch.

## Reviews

`.github/workflows/review.yml` runs `worker/review_job.py --pending` hourly (dispatched by the `cron` function): headless `claude -p` fidelity and novelty drafts for every build-passed submission still missing that gate. Reports go to the orphan branch `review-reports` under `reviews/<submission id>/<gate>.md` (with the prompt beside each), which is also the job's memory of what it has already written, so nothing is paid for twice. Read them with `git fetch origin review-reports && git show origin/review-reports:reviews/<id>/fidelity.md`, then decide with `scripts/ledger.py review <id> --fidelity|--novelty ...`. Secrets: `KOGAION_REVIEW_KEY` (the `review-bot` lab key), `CLAUDE_CODE_OAUTH_TOKEN` (`claude setup-token` on the maintainer's machine; the reviews bill that account at about 1 submission/day).

## Worker

The worker (`worker/README.md`) is the one piece that is not a Neon service: a Linux host with rootless podman and 16 GB of RAM for the sandbox builds, running the user unit `kogaion-worker.service` with `/etc/kogaion/worker.env` (`KOGAION_API_URL=https://api.kogaion-lab.com`, `KOGAION_WORKER_KEY`). It polls `/worker/lease`, so it needs no inbound port and may be off when idle: a submission then waits (`/health` shows `queue_depth` and `oldest_queued_age_s`), and the daily health check complains only when work is waiting and no heartbeat was seen for 15 minutes. A `dead` submission (three expired leases) is a worker crash: read the journal (`journalctl --user -u kogaion-worker -n 200` as the worker user), fix, ask the submitting lab to re-submit. Changing the Lean or Mathlib pin is a PR to `lean/OpenProblems/`; after it merges, rebuild Mathlib on the worker host and refresh its deps directory.

## Keys

Maintainer and worker keys are minted straight into the database, never through the API: `scripts/mint_key.py --role maintainer|worker --name NAME` against `DATABASE_URL` from `neon connection-string`; the key is shown once. The maintainer key lives in `.kogaion/lab.toml`, the worker key in the worker host's `/etc/kogaion/worker.env`. Rotate either with `scripts/mint_key.py --rotate <lab uuid>`.

Lab-role bots — `review-bot` (headless reviews) and `snapshot-bot` (the 15-minute board snapshot) — are ordinary labs, registered through `POST /labs` and rotated through `POST /labs/rotate`. Their keys are the repository secrets `KOGAION_REVIEW_KEY` and `KOGAION_SNAPSHOT_KEY`.

## GitHub App

The archive bot's GitHub App (`kogaion-archive-bot`) is installed on `TRBF/kogaion` with Contents, Pull requests and Issues, each read and write. Its id and a private key are the `api` function's `GITHUB_APP_*` env (above). If the App's login does not match the default `kogaion-archive-bot[bot]`, set the repository variable `ARCHIVE_BOT_LOGIN`, or the merge workflow rejects every PR the bot opens as not-the-bot. Giving the App the *Actions: read and write* permission as well lets the `cron` function use it instead of a PAT.

## Leaderboard

`GET /leaderboard` is public and cached 60 s; `scripts/shared_snapshot.py` commits `site/data/leaderboard.json`
next to the board snapshot. Rollout order:

1. Use the existing GitHub App (kogaion-archive-bot): Settings → Developer settings → GitHub Apps → its page → General; enable
   **Device flow** (under "Identifying and authorizing users"); the Client ID is on the same page; no client secret is used). Paste the Client ID into `GITHUB_OAUTH_CLIENT_ID` in
   `scripts/kogaion_sync.py` and commit it on the feature branch before merging, or set `KOGAION_GITHUB_CLIENT_ID`
   in the environment of every machine that registers. Until the id is set, `register` prints instructions and
   exits 1.
2. `neon deploy` the API. From this moment `POST /labs` rejects registrations without a token (older clients get
   400 `github_required`), and `GET /leaderboard` exists.
3. Merge to main. The snapshot workflow starts writing `site/data/leaderboard.json`; if the API is not deployed
   yet it keeps the previous file and still refreshes the board.
4. Run `scripts/ledger.py link-github` once with the maintainer lab's `.kogaion/lab.toml` so the owner's accepted
   submissions appear under their GitHub login.

## Daily surface

- `curl -s https://api.kogaion-lab.com/health` → `{db, queue_depth, oldest_queued_age_s, worker_last_seen_s, archive_pending}`; `/toolchain` → the pin the worker builds with.
- `scripts/ledger.py review <id>` with no verdict shows one submission's state and, when the build failed, the last 60 lines of its build log.
- `scripts/ledger.py review --list` (maintainer) → submissions that passed the build and wait for a verdict. Each needs the headless report (branch `review-reports`), a read of the worker's checked statement (readable and raw forms, sha256, constant provenance) beside the source quote, then `scripts/ledger.py review <id> --fidelity ... --report ...` and `--novelty ... --citation ... --report ...`.
- Issues labelled `shared-ledger` are opened by the snapshot workflow (two consecutive failures) and the daily health workflow; close them when the cause is fixed, the workflows do not reopen a still-open one.
- `neon status` for the deployment; nothing in it changes state.

## Rotation

| secret | how |
|---|---|
| lab key | the lab calls `POST /labs/rotate` (`curl -X POST -H "Authorization: Bearer <old>" .../labs/rotate`) |
| maintainer / worker key | `scripts/mint_key.py --rotate <lab id>`, then `.kogaion/lab.toml` or the worker's `/etc/kogaion/worker.env` and a worker restart |
| snapshot key | rotate as a lab key, then `gh secret set KOGAION_SNAPSHOT_KEY` |
| review key / Claude token | rotate the `review-bot` lab key, `gh secret set KOGAION_REVIEW_KEY`; `claude setup-token` for a new OAuth token, `gh secret set CLAUDE_CODE_OAUTH_TOKEN` |
| Postgres role password | Neon console (Roles) or `neon roles`; the function's injected `DATABASE_URL` follows automatically |
| GitHub App key | App settings > Private keys > Generate, `neon functions deploy api --src functions/api/index.ts --env "GITHUB_APP_PRIVATE_KEY=$(cat new.pem)"`, delete the local file |
| dispatch token | new fine-grained PAT (Actions: read and write), `neon functions deploy cron --src functions/cron/index.ts --env GITHUB_DISPATCH_TOKEN=...` |

## Incidents

| symptom | what it means | action |
|---|---|---|
| health issue: unreachable or `db` not ok | function failing or Postgres unreachable | `neon logs query --source function --service-name neon-function/api --since 2h`; `neon functions get api` (deployment `completed`?); Neon console for the compute; `neon deploy` to redeploy |
| `api.kogaion-lab.com` fails but the native function URL works | domain binding or DNS | `neon functions domains list` (status, `cname_target`); check the CNAME at Namecheap |
| health issue: queue waiting, no heartbeat | worker host off or unit dead | start the host; as the worker user `systemctl --user restart kogaion-worker.service` |
| submission `dead` | three leases expired (worker crash mid-build) | worker journal; fix; ask the lab to re-submit |
| snapshot issue | API failing for 30+ minutes, each run having retried for about 20 s | as the first row; `neon logs query ... --search "unhandled error"` and `--search "migration failed"` show the API's own errors; the site keeps the last good board and shows "shared board stale" after 24 h |
| scheduled workflows not running | triggers disabled or dispatch credential missing/expired | `neon triggers list`; `neon logs query --service-name neon-function/cron --since 6h`; set `GITHUB_DISPATCH_TOKEN` as above |
| bot PR fails CI | payload outside the allowlist or ledger lint | read `scripts/check_archive_pr.py` output on the PR; add the label `veto`; the lab re-submits |
| bot PR `merge failed: merge conflict outside ledger.jsonl` in the archive-merge log | two submissions touched the same problem files | resolve by hand or add `veto`; conflicts in `ledger.jsonl` alone are merged automatically (union merge) |
| a lab misbehaves | spam, sybil keys, false "already solved" verdicts (many verdicts from one lab on `GET /problems`) | `POST /labs/{id}/disable` (maintainer key) stops its verdicts and coverage from counting; `POST /labs/{id}/revoke` deletes them, with the candidates only that lab touched; registration is capped at 3 per IP per day |

## Cost

Neon Free plan: the project, its compute hours, the two functions and the triggers are inside the free allowances at this traffic (a few requests a minute, one build-gate submission a day); storage is a few MB. GitHub Actions free on a public repo. Headless `claude -p` reviews cost Opus tokens on the owner's account at about 1 submission/day. The worker host is whatever machine runs it.
