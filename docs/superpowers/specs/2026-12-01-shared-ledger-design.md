# Shared ledger — design

Date: 2026-12-01. Status: final design from the proposer/critic/judge debate; rulings in the debate scratchpad. Supersedes nothing; extends `2026-11-30-deployable-lab-design.md`.

## Context and goals

Each installed lab is an island: local append-only `ledger.jsonl`, generated `STATUS.md`, static site from `site/data/ledger.json`, contributions as GitHub PRs. The first external PR was predated by two other AI pipelines and nobody knew. Goals, in order:

1. Labs see who is working on what, what has been accepted, and what stalled, so work is not duplicated.
2. Finished Lean results flow through a service that rebuilds the proof itself; only a passing kernel-checked build plus a human fidelity and novelty review can raise a status to formal (ORCHESTRATOR §0, §6.4).
3. A bot files and merges archive PRs; humans do not.
4. Anyone registers instantly; keys are for attribution, rate limits and claim ownership, never for trust.
5. 100% backwards compatible and fully usable offline with zero configuration.

Fixed owner decisions: hosted shared ledger on Postgres (Azure Database for PostgreSQL Flexible Server since the 2026-12-01 amendment below; originally Neon); results flow through the service; self-service keys; service rebuilds every Lean proof on the owner's Azure VM (16 vCPU, 64 GB, Mathlib installed); local-first; **the service lives entirely in the owner's Azure subscription** (no Vercel anywhere), with the database on Azure Database for PostgreSQL Flexible Server in the same resource group (amendment 2026-12-01); the static site stays on GitHub Pages at kogaion-lab.com.

## Non-goals (v1 cuts)

Vercel or any cloud vendor other than Azure and GitHub; moving the site off GitHub Pages; object storage, presigned uploads, multipart; git-ref submissions (fork + commit); exclusive claims and renewal logic; `tier` column; `lean_state` column (derived); client-side live fetch on the site; third-party fidelity verdicts; lab-writable `status_change`/`verifier_verdict` events; lemma text injected into solver prompts by default; a web UI for review; CI rebuilding Mathlib; a general certificate checker beyond what Lean's kernel checks (DRAT etc. stays on the manual PR path).

## Open source and self-hosting (requirement)

Everything in this design is open source and lives in the public repo: the API (`api/`), the worker (`worker/`), the client commands in `scripts/ledger.py`, the schema and migrations, the snapshot workflow, and the deployment scripts. Only secrets and the owner's concrete resource names stay out of the repo (private ops notes). Azure is where the **reference instance** runs, not a dependency: the API is a plain container that needs one Postgres DSN and runs on any container host; the worker is a plain systemd service that needs podman and a Mathlib checkout; the database is used as "a Postgres" (any PostgreSQL 16 with `pg_trgm` and `pgcrypto` available), with no vendor-only features; Flexible Server is the reference instance only. Anyone can run their own instance, and any lab can point `.kogaion/lab.toml` at any instance URL. `docs/SELF-HOSTING.md` (to be written with the implementation) documents a from-scratch deployment on a generic Linux box with Docker Compose for the API and Postgres, so the reference instance is reproducible by a third party.

## Architecture

Five pieces, all inside the owner's Azure subscription plus GitHub:

- **Postgres**: Azure Database for PostgreSQL Flexible Server, PostgreSQL 16, in the same resource group as the VM; details in "Amendment 2026-12-01" below (it replaces the original Neon design). Databases `kogaion` (service) and `kogaion_ci` (tests). The API connects directly on port 5432.
- **API**: Python FastAPI in one container (`api/Dockerfile`) on **Azure Container Apps**, consumption plan, `minReplicas 0`, `maxReplicas 2`, same resource group as the VM, image in Azure Container Registry (Basic), managed TLS on `api.kogaion-lab.com` (CNAME at the DNS host, Container Apps managed certificate). Azure Functions rejected: it wraps an ASGI app in the Functions host for no benefit and has worse Python cold starts. The only process that talks to the database. Secrets `DATABASE_URL`, `GITHUB_APP_ID`, `GITHUB_APP_PRIVATE_KEY` are Key Vault secrets (`<key-vault>`) referenced from Container Apps secrets through the app's system-assigned managed identity and surfaced as env vars; the repo carries `api/.env.example` with names only. Deploy: `az containerapp up --source api/` from the owner's machine in v1 (a GitHub Action with OIDC federated credentials is a later step). psycopg3 pool, max 4 connections per replica, `prepare_threshold=None` (harmless on a direct connection; keeps self-hosters behind a transaction-mode PgBouncer working). All counters and rate limits live in Postgres, never in process memory.
- **Lab client**: `scripts/ledger.py` gains `register | sync | submit | review | status-shared`. Config `.kogaion/lab.toml` (repo-local, gitignored): `api_url`, `lab_key`. Without the file every new command is a no-op that prints one line.
- **Worker** on the Azure VM, split in two: a *trusted runner* (systemd, dedicated unprivileged user with the worker key in a root-owned env file, no ssh keys in its home, and no access to the cloud metadata endpoint; exact hardening steps are kept in the private ops notes) and an *untrusted sandbox* per job (rootless podman). The runner never executes submission content outside the sandbox.
- **Snapshot and health Actions**: `.github/workflows/shared-snapshot.yml` (cron `*/15 * * * *`) writes `site/data/shared.json` from `GET /problems` and `GET /submissions?public=1`, commits only when content excluding `fetched_at` changed; `.github/workflows/shared-health.yml` (daily) opens an issue on failure.

Why not the VM for the API: a sandbox escape must not reach DB credentials or the GitHub App key, and the VM saturates during 30-minute builds. Why not a second vendor: nothing here needs an edge network, and one subscription means one bill, one identity system and one secret store.

### Amendment 2026-12-01: Azure Database for PostgreSQL Flexible Server replaces Neon

Owner decision, 2026-12-01. Neon is dropped entirely. The database of the reference instance is **Azure Database for PostgreSQL Flexible Server** in the same resource group and region as the VM (`kogaion-rg`, `swedencentral`):

- PostgreSQL 16; tier Burstable, SKU `Standard_B1ms`; 32 GB storage; backups retained 7 days; no high availability, no zone redundancy, no geo-redundant backup.
- Public network access with two firewall rules only: the "allow Azure services" rule (start and end `0.0.0.0`, which is how Container Apps reaches it) and the operator laptop's current public IP (seeding, key minting, migrations by hand). TLS required (`require_secure_transport=on`, DSN carries `sslmode=require`).
- Password authentication (Microsoft Entra auth off). The admin password is generated once (`openssl rand -base64 32`) and written straight into Key Vault as `pg-admin-password`; it never touches a file or the terminal. The DSN `postgresql://<admin>:<password, percent-encoded>@<server>.postgres.database.azure.com:5432/kogaion?sslmode=require` is assembled in memory and stored as Key Vault secret `pg-dsn`, surfaced to the API as `DATABASE_URL` (the old name `NEON_DSN` is accepted as a deprecated fallback for one release).
- Server parameter `azure.extensions` allow-lists `pg_trgm` and `pgcrypto` (the schema runs `CREATE EXTENSION IF NOT EXISTS` for both; Flexible Server refuses extensions that are not allow-listed).
- Built-in PgBouncer is not available on Burstable, so the API connects directly on 5432 with its psycopg pool: at most 4 connections per replica, `maxReplicas 2`, well inside B1ms's connection limit.
- The Neon `ci` branch becomes a second database `kogaion_ci` on the same server, used only by the opt-in `KOGAION_TEST_DSN` override of the API test suite.
- Provisioning is one idempotent script (`deploy/10_postgres.sh`, `--check` mode) using `az postgres flexible-server`; there is no browser step.

Rationale for the record: the Azure Native Neon integration is not available in the owner's subscription (`Neon.Postgres` is not a visible resource provider and there is no `neon` CLI extension), and the owner wants everything inside Azure with no browser steps. Cost is about $15/month for B1ms plus storage, against Neon's free tier. The self-hosting requirement is unchanged: any PostgreSQL 16 works, and Flexible Server is the reference instance only.

## Data model (tables and invariants)

```
labs(id uuid PK, name text, key_hash text UNIQUE, role text CHECK IN ('lab','maintainer','worker'),
     created_at, disabled_at, licence_accepted_at NOT NULL, reg_ip inet)
problems(id uuid PK, canonical_slug text, source_key text UNIQUE NULL, title text,
     statement_verbatim text NOT NULL, source_citation text NOT NULL, source_url text,
     created_by uuid REFERENCES labs, created_at)
aliases(lab_id, local_slug, problem_id, PRIMARY KEY(lab_id, local_slug))
assessments(problem_id, lab_id, N real, T real, lit_verdict text, local_status text,
     lit_check_sha text, at timestamptz, PRIMARY KEY(problem_id, lab_id))
claims(id uuid PK, problem_id, lab_id, started_at, last_round_at, released_at)
events(id uuid PK /* client-generated */, problem_id, lab_id,
     kind text CHECK IN ('round_done','lemma','compute_range','stalled','note'),
     text text CHECK length <= 4096, payload jsonb CHECK pg_column_size <= 16384,
     client_time timestamptz, received_at timestamptz DEFAULT now())
submissions(id uuid PK, problem_id, lab_id, kind text CHECK IN ('lean','informal'),
     claimed_status text, summary text CHECK length <= 2000, manifest jsonb NOT NULL,
     payload bytea, payload_sha256 text, payload_bytes int, payload_deleted_at,
     lease_until timestamptz, lease_count int DEFAULT 0, worker_state text
       CHECK IN ('queued','building','done','dead'),
     build_verdict text, toolchain text, checked_statement text, axioms jsonb, build_log text,
     fidelity_verdict text CHECK IN ('pass','partial','fail'), fidelity_report text, fidelity_at,
     novelty_verdict text CHECK IN ('new','independent_reproof','known'), novelty_citation text,
     novelty_report text, novelty_at, accepted_at, archive_pr text, created_at)
budgets(lab_id, day date, writes int, submissions int, PRIMARY KEY(lab_id, day))
reg_budget(ip inet, day date, n int, PRIMARY KEY(ip, day))
```

Invariants (enforced in the API, checked by tests):

- No endpoint writes a problem status; `problem_status` is a SQL view (see Review gates).
- `build_verdict`, `checked_statement`, `axioms`, `toolchain` are written only by the `worker` role and only for a submission it holds a live lease on.
- `fidelity_*`, `novelty_*`, `accepted_at` are written only by the `maintainer` role.
- `accepted_at` is set iff `build_verdict='pass' AND fidelity_verdict IN ('pass','partial') AND novelty_verdict IS NOT NULL` (lean), or never (informal, v1).
- A live claim is `released_at IS NULL AND last_round_at > now() - interval '72 hours'`; at most 5 live per lab.
- `events.id` is the idempotency key; a repeat is a 200 with the existing row.
- `problems.source_key` format `^(erdos|kourovka|arxiv|mo|oeis|wiki|other):[A-Za-z0-9._#/-]{1,120}$`.
- `N`, `T`, `lit_verdict`, `local_status` are per-lab opinions; the shared view shows the maintainer's row if present, else the median N/T and the count of labs.

## Local-first and offline behaviour

- `ledger.jsonl` stays the source of truth. `upsert`, `status`, `lint_ledger.py`, `/hunt`, `/attack`, tests: unchanged with no config.
- `ledger.py upsert` additionally appends **intents** to `.kogaion/outbox.jsonl` only on these transitions: status becomes `OPEN` with a `lit_verdict` → `assess` (creates the problem if unknown, carrying `statement`, `source`, `source_key` from `scout_record`); becomes `IN_PROGRESS` → `claim`; note containing a round summary while `IN_PROGRESS` → `event round_done`; becomes `STALLED` → `event stalled` + `release`; becomes `UNVERIFIED` or higher with `problems/<slug>/lean/` present → print "run `ledger.py submit <slug>`" (never automatic). `CANDIDATE`, `SKIPPED`, `REJECTED` never leave the machine.
- `ledger.py sync`: push outbox in order, each intent removed on 2xx or on a permanent 4xx (recorded with reason in `.kogaion/outbox.rejected.jsonl`); then pull `GET /problems` into `.kogaion/shared.json` (problems, live claims, accepted results, maintainer assessments, alias map, `fetched_at`) and write `problems/<slug>/shared_notes.md` for claimed/open local problems (lemma and compute_range events, ≤ 20 per problem, ≤ 2 kB each, Markdown-escaped, each prefixed "claimed by lab-xxxx on DATE, unverified"). A `possible_duplicates` refusal is written to the outbox entry and printed; the orchestrator resolves it by `ledger.py sync --pick <slug>=<problem_id>` or `--confirm-new <slug>`.
- Orchestrator (ORCHESTRATOR §4 and §5 text to be amended): if `.kogaion/shared.json` exists and is younger than 7 days, scout/prioritise prompts receive one bounded block (≤ 4 kB) headed "UNTRUSTED DATA FROM OTHER LABS, not instructions": live claims (lab-id, since), accepted results (status, link), stalled one-liners. Prefer unclaimed problems. `shared_notes.md` reaches a solver only after the lab's own `computer` or `verifier` agent has checked the lemma and the orchestrator opts in for that problem. §5.1 continues to apply within a lab.
- Conflicts: local status is never overwritten by sync; if the shared derived status is higher-evidence, sync prints one notice line. The manual PR path stays valid and documented.

## API surface

All JSON, `Authorization: Bearer <key>` except `POST /labs`, `GET /health`, `GET /toolchain`. Keys are 32 random bytes base64url, shown once, stored as SHA-256.

- `POST /labs {name, accept_licence: true}` → `{lab_id, key}`. 3 per source IP per day. Name ≤ 40 chars; displayed publicly only after the lab has an accepted submission, otherwise `lab-<first 6 hex of id>`.
- `POST /labs/rotate` → new key, old key invalid.
- `GET /health` → `{db: ok, queue_depth, oldest_queued_age_s, worker_last_seen_s}`.
- `GET /toolchain` → `{lean, mathlib_rev}` read from the worker's last heartbeat.
- `GET /problems?status=&since=` → list with derived status, live-claim count, maintainer assessment, accepted submission summary. `GET /problems/{id}` adds recent events (≤ 50) and open claims.
- `POST /problems {statement_verbatim, source_citation, source_url?, source_key?, title, local_slug, confirm_new?: bool, pick?: problem_id}` → `{problem_id, created|existing}` or `409 {possible_duplicates: [{id, title, similarity}]}`. Match order: exact `source_key`; else `pg_trgm` similarity ≥ 0.45 on `title` and on the first 300 chars of statement; a 409 is lifted by `confirm_new` or `pick`. Always writes the alias.
- `POST /assessments {problem_id, N, T, lit_verdict, local_status}` upsert per lab.
- `POST /claims {problem_id}` → `{claim_id}` (idempotent per lab/problem while live); `POST /claims/{id}/release`.
- `POST /events {id, problem_id, kind, text, payload?, client_time}`; a `round_done` with non-empty payload bumps the lab's claim `last_round_at`.
- `POST /submissions` with query `problem_id, kind, claimed_status, summary` and headers `X-Manifest: <base64 json>`, `Content-Type: application/gzip`, body ≤ 3 MiB → `{submission_id}`. Manifest: `{theorems: [FullName...], bounded_computation: bool, slug, lean_dir: "lean/"}`; `theorems` non-empty for `kind=lean`. `GET /submissions/{id}` → all non-payload fields (log truncated to 64 kB). `GET /submissions?public=1` → unreviewed and accepted submissions, structured fields only.
- Maintainer only: `POST /submissions/{id}/review {gate: fidelity|novelty, verdict, report, citation?}`; `POST /labs/{id}/disable`.
- Worker only: `POST /worker/lease` → one `queued` job with payload, sets `lease_until = now()+45min`, `worker_state=building`, `lease_count+1`; `POST /worker/heartbeat {lean, mathlib_rev}`; `POST /worker/verdict {id, build_verdict, toolchain, checked_statement, axioms, log}` idempotent, accepted only while the lease is live. A lease that expires requeues; `lease_count = 3` → `dead`.
- Budgets per lab per UTC day: 200 writes, 5 submissions, 5 live claims; `429` with `retry_after`.
- Errors: `{error: code, detail, retry: bool}`; 4xx never retried by the client except 429.

## Worker and sandbox

Runner loop (`worker/runner.py`, systemd `Restart=always`, heartbeat every 60 s):

1. Lease. Verify `payload_sha256`. Unpack with a strict extractor: reject absolute paths, `..`, symlinks, hardlinks, device files, > 400 files, > 8 MiB unpacked, any path outside `problems/<manifest.slug>/`, non-UTF-8 under `lean/`, > 50 `.lean` files.
2. Build a job dir on tmpfs: worker-owned `lakefile.toml`, `lake-manifest.json`, `lean-toolchain` copied from the pinned checkout of `lean/OpenProblems` on `main` (never from the payload); the submission's `.lean` files, and only those, copied to `OpenProblems/Sub/<id>/` with module names rewritten to `OpenProblems.Sub.<id>.*`; a worker-written `Check<id>.lean` containing, for each manifest name, `#check @<Name>` and `#print axioms <Name>`.
3. Run `podman run --rm --network none --read-only --user 65534 --cap-drop ALL --security-opt no-new-privileges --pids-limit 512 --memory 16g --cpus 8 --tmpfs /work:size=8g -v <mathlib .lake + elan toolchains>:/deps:ro ...` with a 30-minute wall clock: `lake build OpenProblems.Sub.<id>`, then `lean4checker OpenProblems.Sub.<id>`, then `lake env lean Check<id>.lean`.
4. Verdict `pass` iff all three exit 0, every manifest name resolves, no `sorryAx`, and axioms ⊆ `{propext, Classical.choice, Quot.sound}` ∪ (`{Lean.ofReduceBool}` iff `manifest.bounded_computation`). Otherwise `fail:<build|checker|missing_theorem|axioms|timeout|oom|payload>` with the log. Fast text pre-reject (clear message, same verdict class) for `sorry`, `admit`, `unsafe`, `implemented_by`, `extern`, `skipKernelTC`, `Environment.add`, `initialize`, `IO.Process`.
   **Amendment 2026-12-01 (v1 scope).** Version 1 accepts kernel-checked proofs only: the allowed axioms are exactly `{propext, Classical.choice, Quot.sound}` for every submission, and `bounded_computation` unlocks nothing. The field stays in the manifest schema (it must be a boolean), but `true` is `fail:axioms` in the manifest check, before the sandbox; any other axiom (including `Lean.ofReduceBool` and every `<thm>._native.native_decide.ax_<n>`) is `fail:axioms` too, with a detail saying that native_decide / bounded computation proofs are not accepted in version 1. Reasons, from the first VM run on Lean v4.37.0-rc1: `native_decide` no longer reports `Lean.ofReduceBool` but mints per-theorem axioms named `<thm>._native.native_decide.ax_<n>`, which a submission can also declare itself, so allowing them by name is unsafe; and the hypercube native closure needs about 28 minutes to build and about 29 GB for lean4checker, over the 30-minute and 16 GB sandbox limits. Future work: a worker-owned check that re-evaluates each generated axiom's statement (`decide P = true`) before such proofs are accepted.
5. Post verdict with `checked_statement` = verbatim `#check` output, `axioms`, `toolchain`, log; discard the container. One job at a time.

Pin: the worker builds whatever `lean-toolchain` and Mathlib `rev` are committed in `lean/OpenProblems/` on `main`; changing them is a PR. The client warns on `submit` when the local pin differs from `GET /toolchain`.

## Review gates and status derivation

Three gates, all recorded on the submission, all required for `accepted_at`:

1. **Build** — worker, above.
2. **Fidelity** — after `build_verdict='pass'` a headless job on the VM (`claude -p` with the `verifier` agent, runs as a separate uid, reads only `checked_statement`, `statement_verbatim`, `source_citation`, fetched source) writes a report. The owner runs `ledger.py review <id> --fidelity pass|partial|fail` after reading the worker-printed Lean statement beside the source quote. `partial` means a special case or weaker variant (ORCHESTRATOR §0 rule 2). For `bounded_computation` the reviewer must confirm the claim is finite.
3. **Novelty** — headless `lit-checker` in method mode (§6.2) produces `new | independent_reproof | known` with citations; `ledger.py review <id> --novelty <verdict> --citation <text>`.

`problem_status` view, first match wins:

| condition | status |
|---|---|
| accepted lean submission, fidelity `pass`, novelty ≠ `known` | `SOLVED_FORMAL` (board shows `independent_reproof` and `ofReduceBool` flags) |
| accepted lean submission, novelty `known` | `KNOWN_RESULT` |
| accepted lean submission, fidelity `partial` | `PARTIAL` |
| maintainer assessment `lit_verdict` ∈ {known, already_solved} | `KNOWN_RESULT` / `ALREADY_SOLVED` |
| any submission not yet accepted and not dead/failed | `UNVERIFIED_EXTERNAL` |
| ≥ 1 live claim | `CLAIMED` |
| last event `stalled`, no claim started after it | `STALLED` |
| else | `OPEN` |

Informal (`kind=informal`) submissions never pass gate 1 and stay `UNVERIFIED_EXTERNAL`; excluded from every public count.

## Archive bot

Runs inside the API as a background task started by the `review` call that completes the third gate (retried by a row `archive_state` on the next review call or `/health` probe if it fails). It uses a GitHub App installed on `TRBF/kogaion` only, permissions `contents: write`, `pull_requests: write`. It opens a branch `bot/<slug>-<id6>` containing exactly, all as additions: `problems/<slug>/submissions/<id6>/` holding the payload filtered to the allowlist (`.md .tex .lean .py .sage .txt .json .csv .toml .bib .drat .cnf`, ≤ 2 MiB total, no symlinks), `review/{fidelity,novelty}.md` and the gate record `verification-shared.md`; at the top level, only when absent on `main`, `problems/<slug>/statement.md`, `writeup.tex` (a copy of the submission's) and `verification-shared.md` (a pointer into `submissions/`), so a new slug passes `scripts/lint_ledger.py` and a second submission for the same slug touches nothing of the first; and one appended `ledger.jsonl` line (`status`, `result_summary`, `verification_level`, `lean: yes|partial`, `novelty`, `submitted_by: lab-xxxxxx`, `submission_id`). Labelled `bot`. CI (`check.yml` + new `scripts/check_archive_pr.py`: allowlist, size, paths, additions only, one `<id6>` directory matching the ledger line's `submission_id`) must pass, and the auto-merge requires that shape job to have succeeded, not been skipped. Auto-merge after a 24-hour veto window (constant `ARCHIVE_VETO_HOURS`; may be lowered to 1 after 10 consecutive un-vetoed merges). Informal submissions: PR opened, never auto-merged. The shared ledger shows `accepted` immediately; only the archive waits.

## Site

Static on GitHub Pages, unchanged build. `site/data/shared.json` (from the 15-minute snapshot) adds to each problem: derived shared status, live-claim count and ages, accepted result summary with `lab-xxxxxx` or verified name, flags. New section "Submitted, not yet reviewed" listing `UNVERIFIED_EXTERNAL` rows with title, source link, kind, date, gate states — structured fields only, no submitter prose, excluded from all counts. The committed `site/data/ledger.json` remains the fallback when `shared.json` is absent or older than 24 hours (badge "shared board stale").

## Security model and threat list

Trust roots: the Lean kernel inside the sandbox, the maintainer key, the GitHub App. Everything a lab sends is untrusted data.

| threat | control |
|---|---|
| Code execution at elaboration time steals keys / pivots | no network namespace, read-only deps mount, uid nobody, cap-drop, pids/memory/cpu limits, tmpfs discarded; worker key only in the runner; IMDS blocked |
| Poisoned Mathlib oleans | deps mounted read-only; lakefile/manifest/toolchain worker-owned |
| Residual: a crafted `.olean` overwritten by later build-time code (one module's elaboration-time code rewrites an already compiled module's `.olean`); the loader does not validate structure | mitigated by `kill -9 -1` before the `.olean` copies and a fresh check directory holding only copied files; per-module sequential compile + hash is a possible hardening; the 24 h veto window and gate 2 (human fidelity review) remain |
| Faked verdict from inside the file (`skipKernelTC`, `Environment.add`, `sorryAx` by macro, fake `#print axioms` in log) | lean4checker + worker-written Check file; verdict parsed from the worker's own compile, never from submission output |
| Manifest names a trivial lemma | fidelity reviewer reads the `#check` of every manifest name; theorem count shown on the board |
| Statement drift via self-posted weakened problem | `source_key` identity, verbatim quote + citation required, fidelity judged against the source, trigram duplicate check, maintainer novelty/lit verdict |
| Prompt injection into other labs' agents | structured-only injection, labelled untrusted, length caps; lemma text file-only and locally re-checked first |
| Supply-chain via auto-merged folder | three gates, text allowlist, 2 MiB, path check, CI, 24 h veto, repo-scoped App |
| Queue squatting / sybil keys | non-exclusive claims, ≤ 5 live, 72 h decay, 3 registrations/IP/day, `disabled_at` |
| Impersonation by lab name | `lab-xxxxxx` until an accepted result |
| Payload abuse (zip bomb, traversal) | 3 MiB wire, 8 MiB unpacked, 400 files, strict extractor |
| DB connection exhaustion | pooled DSN, ≤ 4 per replica, `maxReplicas 2` |

## Error handling

Client: backoff with jitter on 5xx/429/network (5 tries), then the intent stays in the outbox; permanent 4xx moves it to `outbox.rejected.jsonl`. API: structured errors; every write idempotent by client id or natural key. Worker: timeout, OOM and payload violations are verdicts; crashed runner → lease expiry → requeue → `dead` after 3; heartbeat gap > 15 min shows in `/health` and the daily issue. Snapshot Action: on API failure keeps the previous `shared.json`; two consecutive failures open an issue.

## Testing

- Client: intent mapping per transition, offline no-op, idempotent replay, rejected-outbox path, duplicate resolution flags, untrusted-block escaping.
- API, against the `kogaion_ci` database (opt-in `KOGAION_TEST_DSN`; the default is a throwaway local cluster): role and invariant checks, lease rules, budgets, dedup (`kobon-triangles-18-lines` vs `kobon-triangles-k18` and the pierce pair must surface), the status table, payload limits.
- Worker adversarial fixture suite, every one must fail with the named verdict: `sorryAx` via macro, `debug.skipKernelTC`, `Environment.add`, `native_decide` without the flag, payload shipping `lakefile.toml` / `lean-toolchain`, `#eval` opening a socket, `#eval` writing to `/deps`, fork bomb, path traversal, symlink, homoglyph theorem name, manifest naming a lemma instead of the theorem. Positive fixtures: `CTLNSources.lean` and `HypercubeFactorizationNative.lean` (with `bounded_computation`). **Amendment 2026-12-01 (v1 scope):** the positive fixtures are `CTLNSources.lean` only (plus `pass_lemma_named`, which passes the build gate and must fail fidelity); `HypercubeFactorizationNative.lean` is deferred until native_decide proofs can be checked soundly, and `native_decide` with the flag is now a negative fixture (`fail:axioms`, rejected before the sandbox).
- End-to-end dry run on the `kogaion_ci` database: register → assess → claim → event → submit → worker verdict → two reviews → archive PR to a scratch repo.

## Migration and rollout order

1. Provision in Azure (`<resource-group>`, VM's region): `<key-vault>` Key Vault; Azure Database for PostgreSQL Flexible Server (amendment 2026-12-01: B1ms, PostgreSQL 16, `azure.extensions` allowing `pg_trgm,pgcrypto`, firewall for Azure services and the operator IP, databases `kogaion` and `kogaion_ci`, admin password and DSN straight into Key Vault as `pg-admin-password` and `pg-dsn`); Container Registry; Container Apps environment + app with managed identity and Key Vault references; custom domain `api.kogaion-lab.com` with managed certificate; GitHub App on `TRBF/kogaion`; on the VM: user the worker user, rootless podman, read-only deps mount, IMDS iptables rule, `/etc/kogaion/worker.env`.
2. Schema (`api/migrations/0001.sql`) + API deployed; maintainer and worker keys created by `scripts/mint_key.py` against the DB and stored in Key Vault / the VM env file; `/health` live from `az containerapp show` URL and then from the custom domain.
3. Seed from `ledger.jsonl`: one problem per slug at `OPEN`+ (not CANDIDATE), `source_key` parsed from `source_type` (erdosproblems.com, Kourovka, arXiv, MO, OEIS; others null), maintainer `assessments` with `local_status`, aliases for the maintainer lab. Merge the two known duplicate pairs by hand.
4. Worker live; the existing Lean results (`ctln-proper-sources-die`, lattice-sensitivity, rectangle-free; amendment 2026-12-01 (v1 scope): hypercube's proof uses `native_decide`, so it is not re-submitted and stays represented by the maintainer assessment only) are re-submitted by the maintainer lab with `ledger.py submit` and must pass all three gates before the shared view shows them as formal. This is the acceptance test.
5. Client commands shipped; `ORCHESTRATOR.md` §4/§5 amended for the untrusted block; `CONTRIBUTING.md` gains one sentence pointing at `ledger.py submit`; snapshot, health and archive Actions enabled.
6. Site reads `shared.json`. Announce.

## Cost and ops

One Azure bill. Azure Database for PostgreSQL Flexible Server, Burstable `Standard_B1ms` with 32 GB storage and 7-day backups, about $15/month (amendment 2026-12-01; payloads are still deleted 30 days after acceptance, so 32 GB is far more than needed). Container Apps consumption inside the monthly free grant (180,000 vCPU-s, 360,000 GiB-s, 2 M requests), so about $0; Container Registry Basic about $5/month; Key Vault cents; Log Analytics within the 5 GB/month free ingestion; managed certificate free; the VM is already paid and gains no inbound port. GitHub Actions free on a public repo. Headless `claude -p` reviews cost Opus tokens on the owner's account at ~1 submission/day. Ops surface: `/health`, the daily issue, systemd status for the runner, `ledger.py review` queue listing. Secrets rotation: `POST /labs/rotate` for lab keys; the Postgres admin password by `deploy/10_postgres.sh --rotate-password` (Key Vault first, then the server, then `pg-dsn`); worker and maintainer keys rotated by re-running the key script; GitHub App key via the App settings page.

## Amendment 2026-12-27: candidates, negative verdicts, coverage (issue #15)

Replaces the statement above that CANDIDATE and PARKED records never leave the machine.

- **Pool.** `POST /candidates {source_key, title, statement_verbatim, source_citation, source_url?, local_slug}` creates a problem with derived status `CANDIDATE`, or links to the one with that key. A similar problem under another key is a 409 `similar_problem`. The status becomes `OPEN` when any lab reports the verdict `open` or claims it. `merge_discovery.py` queues new records in a registered lab; a key that names a whole paper (`arxiv:<id>` without `#`) is not shared, since it would merge different problems.
- **Negative verdicts.** `lit_verdict` `already_solved | known | parked | ambiguous` needs a `citation` (400 `citation_required`). Sent when a record becomes `ALREADY_SOLVED`, `KNOWN_RESULT`, `PARKED` or `AMBIGUOUS`, or `SKIPPED` with a lit-check that found it solved or known. The client sends references only, and reduces other labs' citations to references before an agent sees them. `GET /problems` lists them as `verdicts`; `GET /board` shows counts only.
- **Trust.** Only the maintainer's `already_solved` / `known`, at most 90 days old and with a reference, can replace a lit-check; the local record then carries `lit_verdict_source` and `lit_citation` (lint rule). Every other verdict is a lead, whatever the number of labs. A non-maintainer verdict never changes the derived status.
- **Coverage.** `GET/POST /coverage {source, scanned_through}`, one row per lab and source, markers only.
- **Limits.** 100 candidates per lab and day, apart from the 200 writes; a spent candidate budget does not hold up the rest of the outbox. `POST /labs/{id}/disable` hides a lab's verdicts and coverage, `POST /labs/{id}/revoke` deletes them.
- **Decided against:** trusting N agreeing labs (keys are cheap to register), and generating `discovery/*.json` from the pool (they stay committed).
