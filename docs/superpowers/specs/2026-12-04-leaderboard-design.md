# Leaderboard: GitHub users and what they solved

Date: 2026-12-04. Status: **approved by the owner** (this file replaces an earlier, unapproved draft with points and
an Elo rating; none of that survives). Extends `2026-12-01-shared-ledger-design.md` and
`2026-12-02-ledger-page-design.md`. The shared ledger runs on Neon (functions/api, Hono); see `docs/OPS.md`.

## What it is

A public page `/leaderboard/` on kogaion-lab.com, fed by a public `GET /leaderboard` on the API, that lists
**GitHub users** ranked by the problems they solved on the shared ledger, and under each user the problems
themselves. To appear, a lab must be tied to a GitHub account through GitHub's device flow; to score, a Lean
submission from one of that user's labs must have passed the three gates (build, fidelity, novelty).

Owner decisions fixed in the brainstorm:

1. Identity is a **verified GitHub login** (device flow at registration), never a self-declared handle.
2. Rank is a **count of accepted solves** with the problems listed. No points, no rating.
3. **Only shared-ledger accepted results count.** The owner's local `ledger.jsonl` results count once they go
   through the same pipeline as everyone else's (ORCHESTRATOR §0: one rule for all).

## Not in scope

Points, Elo or any rating; problem difficulty numbers; per-user history pages; badges, tiers, teams; scouting,
lit-check, lemma or compute credit; informal submissions (they never pass gate 1); importing local-ledger results;
an API-mediated device flow (see "why" below); GitHub organisation membership; changing the README scoreboard;
revoking a link; a Python mirror of the leaderboard computation (the snapshot script stores the API's output).

## Identity

### Schema (additive, idempotent, in `functions/api/schema.ts`)

```
ALTER TABLE labs ADD COLUMN IF NOT EXISTS github_id bigint;
ALTER TABLE labs ADD COLUMN IF NOT EXISTS github_login text;
ALTER TABLE labs ADD COLUMN IF NOT EXISTS github_avatar text;
ALTER TABLE labs ADD COLUMN IF NOT EXISTS github_linked_at timestamptz;
CREATE INDEX IF NOT EXISTS labs_github_id_idx ON labs (github_id);
```

`github_id` is the stable identity; `github_login` and `github_avatar` are display copies refreshed on every link.
Many labs may share one `github_id` (one person, several machines); the leaderboard aggregates by `github_id`.

### Device flow, run by the client

`scripts/kogaion_sync.py register` (and a new `kogaion_sync.py link-github` for a lab that already has a key):

1. `POST https://github.com/login/device/code` with `client_id=GITHUB_OAUTH_CLIENT_ID` and an empty `scope`
   (an empty scope reads the public profile only). The client id is a public constant in
   `scripts/kogaion_sync.py` (the owner creates the OAuth App on GitHub, enables device flow, pastes the id).
2. Print `user_code` and `verification_uri`; poll `POST https://github.com/login/oauth/access_token` every
   `interval` seconds until `access_token`, `expired_token` or `access_denied`.
3. Send the token once to the API: `POST /labs {name, accept_licence, github_token}` or
   `POST /labs/github/link {github_token}` with the lab's bearer key. Then forget it; it is never stored locally.

### API side

- `POST /labs` **requires** `github_token` (400 `github_required` without it). The API calls
  `GET https://api.github.com/user` with the token, 10 s timeout; on 401 it answers 400 `github_token_invalid`,
  on any other failure 502 `github_unavailable` with `retry: true`. On success it inserts the lab with
  `github_id`, `github_login`, `github_avatar`, `github_linked_at = now()`. The token is discarded. Registration
  keeps the 3/IP/day budget; the GitHub call happens **after** the budget charge so a flood cannot make the API
  call GitHub for free.
- `POST /labs/github/link`: roles `lab` and `maintainer`; charges one `writes` budget unit; same lookup; updates
  the four columns on the caller's lab (re-linking to a different account is allowed and simply overwrites;
  history follows the lab, and the lab's past solves now count for the new account).
- The GitHub lookup is an injected interface `GitHubUserLookup { user(token): Promise<{id, login, avatar_url}> }`
  in `functions/api/github.ts`, next to the existing `GitHubClient`, so tests substitute a stub and never reach
  the network. `createApp` takes it in `AppOptions.githubUsers`; `index.ts` passes the real one; `bin/serve.ts`
  passes the real one unless `KOGAION_GITHUB_USERS_STUB=1` (tests), which maps `token:<id>:<login>` to a user.
- `GET /labs/me` is not added; `displayName` is unchanged: the ledger keeps showing lab names or `lab-xxxxxx`.
  The leaderboard is the only place GitHub logins appear.
- Worker and maintainer keys minted by `scripts/mint_key.py` have no GitHub identity unless linked; the worker
  role never appears on the leaderboard.

### Why the client runs the device flow

GitHub's device flow needs only the public client id, so nothing secret is added to either side. Letting the API
drive the flow instead would need two routes, a polling table and a nonce, to protect a scopeless token that is
read once and dropped. `gh auth login` hands the same token to the user's own machine; here it additionally transits
our API over TLS and is not persisted. Accepted.

## Scoring

One **solve** per accepted Lean submission (`kind='lean'`, `accepted_at IS NOT NULL`), classed from its stored gate
verdicts:

| outcome | fidelity | novelty |
|---|---|---|
| `formal` | `pass` | `new` |
| `partial` | `partial` | `new` |
| `reproof` | `pass` or `partial` | `independent_reproof` |
| `known` | `pass` or `partial` | `known` |

Everything else (informal, queued, building, failed build, failed fidelity, awaiting review) contributes nothing
and is not listed. A disabled lab's past solves still count: history is history. A submission whose fidelity was
later re-reviewed to `fail` scores nothing, whatever its novelty.

**Rank** is lexicographic on `(formal desc, partial desc, reproof desc, known desc, first_accepted_at asc,
github_login asc)`. The rank number increments for every row (no shared ranks).

A solve whose problem was registered by a lab of the same GitHub user (`problems.created_by` joins to a lab with
the same `github_id`) carries `self_posted: true` on the solve and is counted in `self_posted` on the user. It is
shown, not blocked: the fidelity and novelty gates are maintainer-only, so a self-posted problem still had to pass
them.

## API

`GET /leaderboard`: public, no key, `Cache-Control: public, max-age=60`, `Access-Control-Allow-Origin: *`,
served from a `LeaderboardCache` with the same TTL and shape as `BoardCache` (and cleared by the same test hook
`POST /__test/board_ttl`, which now sets both). Response:

```
{ "fetched_at": "...+00:00",
  "users": [
    { "rank": 1, "github_id": 123, "login": "trbf", "avatar": "https://avatars.githubusercontent.com/u/123?v=4",
      "labs": 2, "formal": 3, "partial": 1, "reproof": 0, "known": 1, "self_posted": 0,
      "first_accepted_at": "...", "last_accepted_at": "...",
      "solves": [
        { "submission_id": "...", "problem_id": "...", "slug": "erdos-123", "title": "...", "source_url": "...",
          "outcome": "formal", "accepted_at": "...", "archive_pr": "https://github.com/.../pull/42", "self_posted": false }
      ] }
  ] }
```

- `solves` sorted by `accepted_at` desc. Users with zero solves are omitted. No submitter prose (no `summary`).
- `buildLeaderboard(rows, fetchedAt)` in `functions/api/routes/leaderboard.ts` is a pure function of a flat join
  (one row per accepted Lean submission with its lab's `github_*`, the problem's slug, title, source_url and
  poster's `github_id`); the route does one SQL query and calls it. Rows whose lab has `github_id IS NULL` are
  filtered in SQL.
- Timestamps are formatted like `/board` (`+00:00` suffix) so the site's existing date helpers apply.

## Site

`/leaderboard/` mirrors `/ledger/` (`site/app/leaderboard/page.tsx`, `site/components/Leaderboard.tsx`):

- Server-rendered from `site/data/leaderboard.json`, which `scripts/shared_snapshot.py` now also writes from
  `GET /leaderboard` (same "commit only on change, refresh `fetched_at` every REFRESH_HOURS" rule; a failed fetch
  keeps the previous file, same as the board). `site/lib/shared.ts` gains `LEADERBOARD_URL`, the types and the
  `leaderboard` snapshot export. A missing or empty file renders an empty-state line, not an error.
- On load a client component fetches `LEADERBOARD_URL` and swaps in the live table under the existing
  `SharedBadge` (live / snapshot, fetched when).
- Table columns: rank; avatar and login linking to `https://github.com/<login>`; formal; partial; reproof; known;
  last solve date. Each row expands to its solves: outcome chip, title linking to `/p/<slug>/` when this lab has
  the slug (same `localSlugs` trick as the ledger page) else to `source_url`, acceptance date, archive PR link.
  A `self_posted` solve shows a small "own problem" marker.
- Short footer: how a solve is counted (the table above in one sentence) and a link to this spec. Nav gains
  "leaderboard" after "ledger"; the ledger page's `after` paragraph links to it.

## Error handling

- `buildLeaderboard` never throws on odd rows: a missing `slug`/`title` becomes `null`; a verdict combination
  outside the table (should be impossible after acceptance) is counted in a top-level `skipped` integer and
  dropped; a missing `accepted_at` is skipped the same way.
- GitHub unreachable during registration: 502 with `retry: true` and no lab row (the budget unit is spent; a
  registration that hit GitHub's outage costs one of three daily attempts, acceptable).
- Device flow aborted or expired on the client: the script prints the GitHub reason and exits 1 without calling
  the API.

## Testing

- `tests/functions/leaderboard.test.ts` (vitest, pure): each outcome class; rank order and every tie-break;
  aggregation of two labs under one `github_id`; informal, in-flight, failed and unlinked rows produce nothing;
  `self_posted` detection; `skipped` for an impossible verdict pair; `solves` sort; timestamp format.
- `tests/api/test_labs.py` (contract): `POST /labs` without `github_token` is 400 `github_required`; with a bad
  stub token 400 `github_token_invalid`; success stores login and id (visible on the leaderboard after an accepted
  solve); `POST /labs/github/link` with a lab key updates the columns and charges `writes`; worker role is 403.
- `tests/api/test_leaderboard.py` (contract): no key, headers, 60 s cache, and a seeded scenario (two GitHub users,
  three labs, four submissions through accept, fidelity fail and known paths) yielding the hand-written table.
- `tests/test_shared_snapshot.py`: `leaderboard.json` written, unchanged-detection, fetch failure keeps the old file.
- `tests/api/test_schema.py`: the four columns and the index exist after migration.
- Site: `npm run build` produces `out/leaderboard/index.html`; the Pages workflow asserts it alongside the ledger.

## Owner steps

1. Create a GitHub OAuth App (Settings → Developer settings → OAuth Apps), enable **Device flow**, paste its
   client id into `GITHUB_OAUTH_CLIENT_ID` in `scripts/kogaion_sync.py`. No secret is needed or stored.
2. After deploy, run `kogaion_sync.py link-github` once for the maintainer lab so the owner's future accepted
   submissions appear under their GitHub login.
