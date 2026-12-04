# Leaderboard Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A public `/leaderboard/` page and `GET /leaderboard` API that rank verified GitHub users by the problems they solved on the shared ledger, fed by GitHub device-flow identity at lab registration.

**Architecture:** Four nullable `github_*` columns on `labs`; registration and a new link route verify a device-flow token against GitHub's user endpoint through an injectable lookup (stubbed in tests). A pure `buildLeaderboard` function over one SQL join produces the ranked JSON, served from a 60 s cache like `/board`. The snapshot script commits `site/data/leaderboard.json`; a Next.js page renders it and swaps in the live board on load. The client script runs the device flow itself.

**Tech Stack:** TypeScript (Hono on Neon Functions, zod, pg), vitest; Python 3 stdlib client and snapshot script, pytest + httpx contract suite; Next.js 16 static export on GitHub Pages.

**Spec:** `docs/superpowers/specs/2026-12-04-leaderboard-design.md`. Read it first.

## Global Constraints

- Only accepted Lean submissions (`kind='lean'`, `accepted_at IS NOT NULL`) ever count; informal, in-flight and failed rows contribute nothing (ORCHESTRATOR §0).
- Rank is lexicographic on `(formal desc, partial desc, reproof desc, known desc, first_accepted_at asc, login asc)`; rank numbers never tie.
- Outcome table: `formal` = fidelity `pass` + novelty `new`; `partial` = fidelity `partial` + novelty `new`; `reproof` = novelty `independent_reproof` with fidelity `pass` or `partial`; `known` = novelty `known`.
- No submitter prose (`summary`) anywhere in the leaderboard JSON or page.
- GitHub logins appear only on the leaderboard; `displayName` and the ledger page are unchanged.
- The GitHub token is read once by the API and never stored or logged; the client never persists it.
- Schema changes are additive and idempotent (`ADD COLUMN IF NOT EXISTS`, `CREATE INDEX IF NOT EXISTS`).
- `GET /leaderboard`: public, `Cache-Control: public, max-age=60`, `Access-Control-Allow-Origin: *`, timestamps with `+00:00`.
- No absolute machine paths anywhere (CLAUDE.md). Python is `.venv/bin/python`; the API contract suite is `.venv-api/bin/python -m pytest tests/api -q`; vitest is `npm test`.
- Commit after every task. Commit messages end with `Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>`.

## File Structure

| File | Responsibility |
|---|---|
| `functions/api/schema.ts` (modify) | four `github_*` columns and their index |
| `functions/api/github.ts` (modify) | `GitHubUser`, `GitHubUserLookup`, `GitHubUsers` (real), `StubGitHubUsers` (tests), `githubUsersFromEnv`, `fetchTransportWith(timeout)` |
| `functions/api/routes/labs.ts` (modify) | `github_token` on `POST /labs`; new `POST /labs/github/link`; `lookupUser` error mapping |
| `functions/api/routes/leaderboard.ts` (create) | `classify`, `buildLeaderboard`, `LEADERBOARD_SQL`, `LeaderboardCache`, `leaderboardRoutes` |
| `functions/api/app.ts` (modify) | `githubUsers` option, leaderboard cache + route, test hook clears both caches |
| `functions/api/index.ts`, `functions/api/bin/serve.ts` (modify) | pass the lookup (real on Neon; env-switched stub for the test server) |
| `scripts/shared_snapshot.py` (modify) | also writes `site/data/leaderboard.json` |
| `scripts/kogaion_sync.py` (modify) | device flow, `register` sends the token, new `link-github` |
| `scripts/ledger.py` (modify) | dispatches `link-github` |
| `site/lib/shared.ts` (modify) | leaderboard types, `LEADERBOARD_URL`, `leaderboardSnapshot` |
| `site/components/Leaderboard.tsx` (create) | client table with live swap and expandable solves |
| `site/app/leaderboard/page.tsx` (create) | server-rendered page |
| `site/app/layout.tsx`, `site/app/ledger/page.tsx` (modify) | nav link, cross-link |
| `site/data/leaderboard.json` (create) | committed snapshot (starts empty) |
| `.github/workflows/shared-snapshot.yml`, `check.yml`, `pages.yml` (modify) | commit the new file, ignore it for CI, assert the page builds |
| `docs/RUNNING.md`, `docs/SELF-HOSTING.md`, `docs/OPS.md` (modify) | register instructions, stub env var, owner steps |
| Tests | `tests/api/test_schema.py`, `tests/api/test_labs.py`, `tests/api/test_hardening.py`, `tests/api/test_leaderboard.py` (create), `tests/api/conftest.py`, `tests/functions/unit.test.ts`, `tests/functions/leaderboard.test.ts` (create), `tests/test_shared_snapshot.py`, `tests/test_kogaion_sync.py` |

Work in a worktree on branch `leaderboard` off `main`. Symlink `.venv` and `node_modules` from the main checkout into the worktree if they are missing (`ln -s <main-checkout>/.venv .venv`), never commit them.

---

### Task 1: GitHub identity columns on `labs`

**Files:**
- Modify: `functions/api/schema.ts` (after the `ALTER TABLE submissions ... archive_at` line)
- Test: `tests/api/test_schema.py`

**Interfaces:**
- Produces: columns `labs.github_id bigint`, `labs.github_login text`, `labs.github_avatar text`, `labs.github_linked_at timestamptz`, index `labs_github_id_idx ON labs (github_id)`.

- [ ] **Step 1: Write the failing test**

Append to `tests/api/test_schema.py`:

```python
def test_github_identity_columns_exist(db):
    cols = {r["column_name"]: r["data_type"] for r in db.all(
        "SELECT column_name, data_type FROM information_schema.columns WHERE table_name='labs'")}
    assert cols["github_id"] == "bigint" and cols["github_login"] == "text" and cols["github_avatar"] == "text"
    assert cols["github_linked_at"] == "timestamp with time zone"
    idx = {r["indexdef"].split(" ON ", 1)[1] for r in db.all("SELECT indexdef FROM pg_indexes WHERE schemaname='public'")}
    assert "public.labs USING btree (github_id)" in idx
```

- [ ] **Step 2: Run test to verify it fails**

Run: `.venv-api/bin/python -m pytest tests/api/test_schema.py -q -k github`
Expected: FAIL with `KeyError: 'github_id'`

- [ ] **Step 3: Add the columns**

In `functions/api/schema.ts`, directly after the line `ALTER TABLE submissions ADD COLUMN IF NOT EXISTS archive_at timestamptz;` insert:

```sql
-- verified GitHub identity (device flow at registration or POST /labs/github/link); null for unlinked labs
ALTER TABLE labs ADD COLUMN IF NOT EXISTS github_id bigint;
ALTER TABLE labs ADD COLUMN IF NOT EXISTS github_login text;
ALTER TABLE labs ADD COLUMN IF NOT EXISTS github_avatar text;
ALTER TABLE labs ADD COLUMN IF NOT EXISTS github_linked_at timestamptz;
CREATE INDEX IF NOT EXISTS labs_github_id_idx ON labs (github_id);
```

- [ ] **Step 4: Run the schema tests**

Run: `.venv-api/bin/python -m pytest tests/api/test_schema.py -q`
Expected: all pass, including `test_migrate_is_idempotent`.

- [ ] **Step 5: Commit**

```bash
git add functions/api/schema.ts tests/api/test_schema.py
git commit -m "schema: github identity columns on labs

Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>"
```

---

### Task 2: GitHub user lookup (real and stub)

**Files:**
- Modify: `functions/api/github.ts`
- Test: `tests/functions/unit.test.ts`

**Interfaces:**
- Produces:
  ```ts
  export interface GitHubUser { id: number; login: string; avatar_url: string }
  export interface GitHubUserLookup { user(token: string): Promise<GitHubUser> }   // throws GitHubError
  export class GitHubUsers implements GitHubUserLookup { constructor(transport?: Transport, api?: string) }
  export class StubGitHubUsers implements GitHubUserLookup {}   // token "token:<id>:<login>"
  export function githubUsersFromEnv(env?: Record<string, string | undefined>): GitHubUserLookup
  export function fetchTransportWith(timeoutMs: number): Transport
  ```
- A bad token is a `GitHubError` with `status === 401`; any other failure is a `GitHubError` with another status (502 for a transport exception).

- [ ] **Step 1: Write the failing tests**

Add to `tests/functions/unit.test.ts`. Extend the import line from `../../functions/api/github.ts` (add one if absent):

```ts
import { GitHubError, GitHubUsers, StubGitHubUsers, githubUsersFromEnv } from "../../functions/api/github.ts";
import type { Transport } from "../../functions/api/github.ts";
```

and append:

```ts
describe("github user lookup", () => {
  it("reads id, login and avatar from GET /user with the token as a bearer", async () => {
    const seen: { url: string; headers: Record<string, string> }[] = [];
    const t: Transport = async (_m, url, _b, headers) => { seen.push({ url, headers }); return [200, { id: 42, login: "octo", avatar_url: "https://a/42" }]; };
    const u = await new GitHubUsers(t).user("gho_x");
    expect(u).toEqual({ id: 42, login: "octo", avatar_url: "https://a/42" });
    expect(seen[0].url).toBe("https://api.github.com/user");
    expect(seen[0].headers.Authorization).toBe("Bearer gho_x");
  });

  it("maps a 401 and a malformed body to GitHubError", async () => {
    await expect(new GitHubUsers(async () => [401, { message: "Bad credentials" }]).user("x")).rejects.toMatchObject({ status: 401 });
    await expect(new GitHubUsers(async () => [200, { nope: true }]).user("x")).rejects.toBeInstanceOf(GitHubError);
    await expect(new GitHubUsers(async () => { throw new Error("socket"); }).user("x")).rejects.toMatchObject({ status: 502 });
  });

  it("the stub parses token:<id>:<login> and rejects anything else as 401", async () => {
    const s = new StubGitHubUsers();
    expect(await s.user("token:7:ada")).toEqual({ id: 7, login: "ada", avatar_url: "https://avatars.githubusercontent.com/u/7?v=4" });
    await expect(s.user("gho_real")).rejects.toMatchObject({ status: 401 });
    expect(githubUsersFromEnv({ KOGAION_GITHUB_USERS_STUB: "1" })).toBeInstanceOf(StubGitHubUsers);
    expect(githubUsersFromEnv({})).toBeInstanceOf(GitHubUsers);
  });
});
```

- [ ] **Step 2: Run to verify failure**

Run: `npx vitest run tests/functions/unit.test.ts`
Expected: FAIL, `GitHubUsers` is not exported.

- [ ] **Step 3: Implement in `functions/api/github.ts`**

Replace the `fetchTransport` definition with a factory plus the default:

```ts
export function fetchTransportWith(timeoutMs: number): Transport {
  return async (method, url, body, headers) => {
    const r = await fetch(url, { method, headers, body: body === null ? undefined : JSON.stringify(body), signal: AbortSignal.timeout(timeoutMs) });
    const raw = await r.text();
    if (!raw) return [r.status, null];
    try {
      return [r.status, JSON.parse(raw)];
    } catch {
      return [r.status, { message: raw.slice(0, 300) }];
    }
  };
}
export const fetchTransport: Transport = fetchTransportWith(60_000);
```

Append at the end of the file:

```ts
// ---------------------------------------------------------------- GitHub user identity (leaderboard)

export interface GitHubUser { id: number; login: string; avatar_url: string }

/** Resolves a user's OAuth token (device flow, empty scope) to their GitHub identity. Throws GitHubError: 401 for a
 *  bad token, any other status when GitHub is unreachable or answers oddly. The token is used once and never kept. */
export interface GitHubUserLookup { user(token: string): Promise<GitHubUser> }

export const USER_LOOKUP_TIMEOUT_MS = 10_000;

export class GitHubUsers implements GitHubUserLookup {
  transport: Transport;
  api: string;
  constructor(transport: Transport = fetchTransportWith(USER_LOOKUP_TIMEOUT_MS), api = API) { this.transport = transport; this.api = api; }

  async user(token: string): Promise<GitHubUser> {
    let st: number, j: Json;
    try {
      [st, j] = await this.transport("GET", `${this.api}/user`, null, {
        Authorization: `Bearer ${token}`, Accept: "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "kogaion-shared-ledger" });
    } catch (e) {
      throw new GitHubError(502, e instanceof Error ? e.message : String(e));
    }
    if (st !== 200) throw new GitHubError(st, j && typeof j === "object" && "message" in j ? j.message : j);
    if (!j || typeof j.id !== "number" || typeof j.login !== "string") throw new GitHubError(502, "unexpected /user body");
    return { id: j.id, login: j.login, avatar_url: typeof j.avatar_url === "string" ? j.avatar_url : "" };
  }
}

/** Test double for the contract suite (KOGAION_GITHUB_USERS_STUB=1 on the plain server): "token:<id>:<login>". */
export class StubGitHubUsers implements GitHubUserLookup {
  async user(token: string): Promise<GitHubUser> {
    const m = /^token:(\d{1,15}):([A-Za-z0-9-]{1,39})$/.exec(token);
    if (!m) throw new GitHubError(401, "Bad credentials");
    return { id: Number(m[1]), login: m[2], avatar_url: `https://avatars.githubusercontent.com/u/${m[1]}?v=4` };
  }
}

export function githubUsersFromEnv(env: Record<string, string | undefined> = process.env): GitHubUserLookup {
  return env.KOGAION_GITHUB_USERS_STUB === "1" ? new StubGitHubUsers() : new GitHubUsers();
}
```

- [ ] **Step 4: Run the unit tests**

Run: `npx vitest run tests/functions/unit.test.ts`
Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add functions/api/github.ts tests/functions/unit.test.ts
git commit -m "api: GitHub user lookup with a stub for the contract suite

Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>"
```

---

### Task 3: Registration requires a GitHub token; `POST /labs/github/link`

**Files:**
- Modify: `functions/api/routes/labs.ts`, `functions/api/app.ts`, `functions/api/index.ts`, `functions/api/bin/serve.ts`
- Modify: `tests/api/conftest.py` (env), `tests/api/test_labs.py`, `tests/api/test_hardening.py:27-31`

**Interfaces:**
- Consumes: `GitHubUserLookup`, `StubGitHubUsers`, `GitHubUsers`, `githubUsersFromEnv`, `GitHubError` (Task 2); `charge`, `me`, `requireRole` from `functions/api/auth.ts`.
- Produces: `labsRoutes(db, peerIp, users)`; `AppOptions.githubUsers?: GitHubUserLookup` (default `githubUsersFromEnv()`); error codes `github_required` (400), `github_token_invalid` (400), `github_unavailable` (502, retry true); `POST /labs/github/link` → `{lab_id, github_login}`.

- [ ] **Step 1: Point the test server at the stub**

In `tests/api/conftest.py`, in `api_url`, change the env line to:

```python
    env = {**os.environ, "DATABASE_URL": pg_dsn, "PORT": str(port), "HOST": "127.0.0.1", "KOGAION_TEST_HOOKS": "1", "KOGAION_GITHUB_USERS_STUB": "1"}
```

Add a module-level helper after `new_key()`:

```python
def gh(i, login):
    """A stub GitHub token the test server resolves to user id `i`, login `login` (StubGitHubUsers)."""
    return f"token:{i}:{login}"
```

- [ ] **Step 2: Update existing registration tests and write the new ones**

In `tests/api/test_hardening.py` lines 27, 29 and 31 add `"github_token": "token:1:h"` to each JSON body (same token is fine; the test is about IPs).

Replace `tests/api/test_labs.py`'s first two tests with:

```python
from .conftest import gh

def test_register_returns_key_once_and_requires_licence_and_github(client, db):
    r = client.post("/labs", json={"name": "alpha", "accept_licence": True, "github_token": gh(1001, "alpha-dev")})
    assert r.status_code == 201 and r.json()["key"] and r.json()["lab_id"]
    row = db.one("SELECT github_id, github_login, github_avatar, github_linked_at FROM labs WHERE id=%s", (r.json()["lab_id"],))
    assert row["github_id"] == 1001 and row["github_login"] == "alpha-dev" and row["github_avatar"].endswith("/u/1001?v=4") and row["github_linked_at"]
    r2 = client.post("/labs", json={"name": "beta", "accept_licence": False, "github_token": gh(1, "b")})
    assert r2.status_code == 400 and r2.json()["error"] == "licence_required"
    r3 = client.post("/labs", json={"name": "gamma", "accept_licence": True})
    assert r3.status_code == 400 and r3.json()["error"] == "github_required"
    r4 = client.post("/labs", json={"name": "delta", "accept_licence": True, "github_token": "gho_notastub"})
    assert r4.status_code == 400 and r4.json()["error"] == "github_token_invalid" and r4.json()["retry"] is False

def test_registration_rate_limited_per_ip(client):
    for i in range(3):
        assert client.post("/labs", json={"name": f"l{i}", "accept_licence": True, "github_token": gh(i + 1, f"l{i}")}).status_code == 201
    r = client.post("/labs", json={"name": "l4", "accept_licence": True, "github_token": gh(9, "l4")})
    assert r.status_code == 429 and r.json()["retry"] is True and "retry_after" in r.json()

def test_bad_github_token_still_spends_a_registration(client):
    for _ in range(3):
        assert client.post("/labs", json={"name": "x", "accept_licence": True, "github_token": "bad"}).status_code == 400
    assert client.post("/labs", json={"name": "x", "accept_licence": True, "github_token": gh(1, "x")}).status_code == 429

def test_link_github_updates_the_caller_and_charges_writes(client, db, lab, worker):
    r = client.post("/labs/github/link", json={"github_token": gh(77, "seven")}, headers=lab["headers"])
    assert r.status_code == 200 and r.json() == {"lab_id": lab["id"], "github_login": "seven"}
    row = db.one("SELECT github_id, github_login FROM labs WHERE id=%s", (lab["id"],))
    assert row["github_id"] == 77 and row["github_login"] == "seven"
    assert db.one("SELECT writes FROM budgets WHERE lab_id=%s", (lab["id"],))["writes"] == 1
    r2 = client.post("/labs/github/link", json={"github_token": gh(78, "eight")}, headers=lab["headers"])   # re-link overwrites
    assert r2.status_code == 200 and db.one("SELECT github_login FROM labs WHERE id=%s", (lab["id"],))["github_login"] == "eight"
    assert client.post("/labs/github/link", json={"github_token": "bad"}, headers=lab["headers"]).json()["error"] == "github_token_invalid"
    assert client.post("/labs/github/link", json={"github_token": gh(1, "w")}, headers=worker["headers"]).status_code == 403
    assert client.post("/labs/github/link", json={"github_token": gh(1, "w")}).status_code == 401
```

Keep the other tests in the file as they are.

- [ ] **Step 3: Run to verify failure**

Run: `.venv-api/bin/python -m pytest tests/api/test_labs.py -q`
Expected: FAIL (`github_required` never returned; link route 404).

- [ ] **Step 4: Implement the routes**

Replace `functions/api/routes/labs.ts` imports and the `Register` schema and `labsRoutes` with:

```ts
import { Hono } from "hono";
import { isIP } from "node:net";
import type { Context } from "hono";
import { charge, chargeRegistration, me, newKey, requireRole } from "../auth.ts";
import type { Env } from "../auth.ts";
import type { Db } from "../db.ts";
import { ApiError } from "../errors.ts";
import { GitHubError } from "../github.ts";
import type { GitHubUser, GitHubUserLookup } from "../github.ts";
import { jsonBody, z } from "../validate.ts";

export type PeerIp = (c: Context<any>) => string | undefined;

/** The rightmost X-Forwarded-For hop is the one our ingress appended (the peer it saw); everything to its left is
 *  client-supplied and spoofable. Without the header, the socket peer (when the runtime exposes it). */
export function clientIp(c: Context<any>, peerIp?: PeerIp): string {
  const xff = c.req.header("x-forwarded-for");
  if (xff) {
    const hop = xff.split(",").at(-1)!.trim();
    if (isIP(hop)) return hop;
  }
  return peerIp?.(c) ?? "0.0.0.0";
}

const Register = z.object({ name: z.string().min(1).max(40), accept_licence: z.boolean().default(false), github_token: z.string().max(512).optional() });
const Link = z.object({ github_token: z.string().min(1).max(512) });

/** Resolve a device-flow token to a GitHub user, mapping GitHub's answers to API errors. The token is not logged. */
export async function lookupUser(users: GitHubUserLookup, token: string): Promise<GitHubUser> {
  try {
    return await users.user(token);
  } catch (e) {
    if (e instanceof GitHubError && e.status === 401) throw new ApiError(400, "github_token_invalid", "GitHub did not accept the token");
    console.warn(`github user lookup failed: ${e instanceof GitHubError ? `status ${e.status}` : "transport error"}`);
    throw new ApiError(502, "github_unavailable", "could not reach GitHub to verify the token", true);
  }
}

export function labsRoutes(db: Db, peerIp: PeerIp | undefined, users: GitHubUserLookup): Hono<Env> {
  const r = new Hono<Env>();

  r.post("/labs", async (c) => {
    const body = await jsonBody(c, Register);
    if (!body.accept_licence) throw new ApiError(400, "licence_required", "set accept_licence=true to register");
    if (!body.github_token) throw new ApiError(400, "github_required", "register with a GitHub device-flow token (github_token); see docs/RUNNING.md");
    const ip = clientIp(c, peerIp);
    await chargeRegistration(db, ip);                    // before the GitHub call: a flood must pay before it makes us call out
    const u = await lookupUser(users, body.github_token);
    const { key, hash } = newKey();
    const row = await db.one(`INSERT INTO labs(name,key_hash,role,licence_accepted_at,reg_ip,github_id,github_login,github_avatar,github_linked_at)
                              VALUES ($1,$2,'lab',now(),$3,$4,$5,$6,now()) RETURNING id`, [body.name, hash, ip, u.id, u.login, u.avatar_url]);
    return c.json({ lab_id: String(row!.id), key }, 201);
  });

  r.post("/labs/github/link", requireRole(db, "lab", "maintainer"), async (c) => {
    const body = await jsonBody(c, Link);
    await charge(db, me(c).id, "writes");
    const u = await lookupUser(users, body.github_token);
    await db.exec("UPDATE labs SET github_id=$1, github_login=$2, github_avatar=$3, github_linked_at=now() WHERE id=$4", [u.id, u.login, u.avatar_url, me(c).id]);
    return c.json({ lab_id: me(c).id, github_login: u.login });
  });

  r.post("/labs/rotate", requireRole(db, "lab", "maintainer", "worker"), async (c) => {
    const { key, hash } = newKey();
    await db.exec("UPDATE labs SET key_hash=$1 WHERE id=$2", [hash, me(c).id]);
    return c.json({ lab_id: me(c).id, key });
  });

  r.post("/labs/:lab_id/disable", requireRole(db, "maintainer"), async (c) => {
    const labId = c.req.param("lab_id");
    const n = await db.exec("UPDATE labs SET disabled_at=now() WHERE id=$1 AND disabled_at IS NULL", [labId]);
    if (n === 0) throw new ApiError(404, "not_found", "lab not found or already disabled");
    return c.json({ disabled: labId });
  });

  return r;
}
```

Check `charge` is exported from `functions/api/auth.ts` (it is: `export async function charge(db, labId, kind)`).

In `functions/api/app.ts`:
- add `import { githubUsersFromEnv } from "./github.ts";` and `import type { GitHubApp, GitHubClient, GitHubUserLookup } from "./github.ts";` (merge with the existing type import);
- add to `AppOptions`: `/** resolves registration tokens to GitHub users; the stub when KOGAION_GITHUB_USERS_STUB=1 */ githubUsers?: GitHubUserLookup;`
- in `createApp`, before the routes: `const users = opts.githubUsers ?? githubUsersFromEnv();`
- change the labs route line to `app.route("/", labsRoutes(db, opts.peerIp, users));`

In `functions/api/index.ts`: import `GitHubUsers` from `./github.ts` and pass `githubUsers: new GitHubUsers(),` to `createApp` (production never uses the stub, whatever the env says).

In `functions/api/bin/serve.ts`: import `githubUsersFromEnv` and pass `githubUsers: githubUsersFromEnv(),`. Update the header comment: `KOGAION_GITHUB_USERS_STUB=1 replaces the GitHub user lookup with a stub ("token:<id>:<login>"); tests only, never in production.`

- [ ] **Step 5: Run the contract suite for labs and hardening, then the vitest suite**

Run: `.venv-api/bin/python -m pytest tests/api/test_labs.py tests/api/test_hardening.py -q && npm test`
Expected: PASS. (`tests/functions` creates labs by SQL and never registers, so nothing there changes.)

- [ ] **Step 6: Commit**

```bash
git add functions/api/routes/labs.ts functions/api/app.ts functions/api/index.ts functions/api/bin/serve.ts tests/api/conftest.py tests/api/test_labs.py tests/api/test_hardening.py
git commit -m "api: registration needs a GitHub device-flow token; POST /labs/github/link

Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>"
```

---

### Task 4: `buildLeaderboard` and `GET /leaderboard`

**Files:**
- Create: `functions/api/routes/leaderboard.ts`
- Modify: `functions/api/app.ts`
- Test: `tests/functions/leaderboard.test.ts` (create), `tests/api/test_leaderboard.py` (create)

**Interfaces:**
- Produces:
  ```ts
  export type Outcome = "formal" | "partial" | "reproof" | "known";
  export interface SolveRow { submission_id: string; problem_id: string; accepted_at: string | null; fidelity_verdict: string | null; novelty_verdict: string | null; archive_pr: string | null; lab_id: string; github_id: number | string | null; github_login: string | null; github_avatar: string | null; slug: string | null; title: string | null; source_url: string | null; poster_github_id: number | string | null }
  export function classify(fidelity: string | null, novelty: string | null): Outcome | null
  export function buildLeaderboard(rows: SolveRow[], fetchedAt: string): Leaderboard
  export const LEADERBOARD_SQL: string
  export class LeaderboardCache { ttlS: number; clear(): void; get(db: Db): Promise<unknown> }
  export function leaderboardRoutes(db: Db, cache: LeaderboardCache): Hono<Env>
  ```
  JSON shape (the spec's): `{ fetched_at, skipped, users: [{ rank, github_id, login, avatar, labs, formal, partial, reproof, known, self_posted, first_accepted_at, last_accepted_at, solves: [{ submission_id, problem_id, slug, title, source_url, outcome, accepted_at, archive_pr, self_posted }] }] }`.
- `App` gains `leaderboard: LeaderboardCache`; the test hook `POST /__test/board_ttl` applies `ttl`/`clear` to both caches.

- [ ] **Step 1: Write the pure-function tests**

Create `tests/functions/leaderboard.test.ts`:

```ts
import { describe, expect, it } from "vitest";
import { buildLeaderboard, classify } from "../../functions/api/routes/leaderboard.ts";
import type { SolveRow } from "../../functions/api/routes/leaderboard.ts";

const T = (d: number) => `2026-12-0${d}T10:00:00+00:00`;
function row(o: Partial<SolveRow> & { submission_id: string }): SolveRow {
  return { problem_id: "p-" + o.submission_id, accepted_at: T(1), fidelity_verdict: "pass", novelty_verdict: "new", archive_pr: null, lab_id: "lab-a",
    github_id: 1, github_login: "ada", github_avatar: "https://a/1", slug: "s-" + o.submission_id, title: "T " + o.submission_id, source_url: null, poster_github_id: null, ...o };
}

describe("classify", () => {
  it("follows the spec's outcome table and rejects everything else", () => {
    expect(classify("pass", "new")).toBe("formal");
    expect(classify("partial", "new")).toBe("partial");
    expect(classify("pass", "independent_reproof")).toBe("reproof");
    expect(classify("partial", "independent_reproof")).toBe("reproof");
    expect(classify("pass", "known")).toBe("known");
    expect(classify("partial", "known")).toBe("known");
    expect(classify("fail", "new")).toBeNull();
    expect(classify("pass", null)).toBeNull();
    expect(classify(null, "new")).toBeNull();
  });
});

describe("buildLeaderboard", () => {
  it("aggregates several labs of one GitHub user and ranks lexicographically on the four counts", () => {
    const rows = [
      row({ submission_id: "a1", github_id: 1, github_login: "ada", lab_id: "lab-a", accepted_at: T(3) }),
      row({ submission_id: "a2", github_id: 1, github_login: "ada", lab_id: "lab-a2", accepted_at: T(1), fidelity_verdict: "partial" }),
      row({ submission_id: "b1", github_id: 2, github_login: "bob", lab_id: "lab-b", accepted_at: T(2), github_avatar: "https://a/2" }),
      row({ submission_id: "b2", github_id: 2, github_login: "bob", lab_id: "lab-b", accepted_at: T(4), novelty_verdict: "known" }),
      row({ submission_id: "b3", github_id: 2, github_login: "bob", lab_id: "lab-b", accepted_at: T(5), novelty_verdict: "independent_reproof" }),
    ];
    const lb = buildLeaderboard(rows, "F");
    expect(lb.fetched_at).toBe("F"); expect(lb.skipped).toBe(0);
    expect(lb.users.map((u) => [u.rank, u.login, u.formal, u.partial, u.reproof, u.known])).toEqual([[1, "ada", 1, 1, 0, 0], [2, "bob", 1, 0, 1, 1]]);
    const ada = lb.users[0];
    expect(ada).toMatchObject({ github_id: 1, avatar: "https://a/1", labs: 2, self_posted: 0, first_accepted_at: T(1), last_accepted_at: T(3) });
    expect(ada.solves.map((s) => [s.submission_id, s.outcome])).toEqual([["a1", "formal"], ["a2", "partial"]]);   // newest first
    expect(Object.keys(ada.solves[0]).sort()).toEqual(["accepted_at", "archive_pr", "outcome", "problem_id", "self_posted", "slug", "source_url", "submission_id", "title"]);
  });

  it("breaks ties on first acceptance then login, and never shares a rank", () => {
    const rows = [
      row({ submission_id: "z", github_id: 3, github_login: "zed", accepted_at: T(2) }),
      row({ submission_id: "y", github_id: 4, github_login: "yan", accepted_at: T(2) }),
      row({ submission_id: "x", github_id: 5, github_login: "xi", accepted_at: T(1) }),
    ];
    expect(buildLeaderboard(rows, "F").users.map((u) => [u.rank, u.login])).toEqual([[1, "xi"], [2, "yan"], [3, "zed"]]);
  });

  it("flags self-posted problems and counts them per user", () => {
    const rows = [row({ submission_id: "a", github_id: 1, poster_github_id: 1 }), row({ submission_id: "b", github_id: 1, poster_github_id: 2 })];
    const u = buildLeaderboard(rows, "F").users[0];
    expect(u.self_posted).toBe(1);
    expect(u.solves.map((s) => [s.submission_id, s.self_posted])).toEqual([["a", true], ["b", false]]);
  });

  it("skips rows outside the outcome table or without a timestamp, and drops unlinked labs", () => {
    const rows = [
      row({ submission_id: "ok" }),
      row({ submission_id: "nofid", fidelity_verdict: "fail" }),
      row({ submission_id: "notime", accepted_at: null }),
      row({ submission_id: "unlinked", github_id: null, github_login: null }),
    ];
    const lb = buildLeaderboard(rows, "F");
    expect(lb.skipped).toBe(2);
    expect(lb.users).toHaveLength(1); expect(lb.users[0].solves.map((s) => s.submission_id)).toEqual(["ok"]);
  });

  it("accepts a bigint github_id delivered as text and nulls missing slug and title", () => {
    const u = buildLeaderboard([row({ submission_id: "a", github_id: "123456789012", slug: null, title: null })], "F").users[0];
    expect(u.github_id).toBe(123456789012); expect(u.solves[0].slug).toBeNull(); expect(u.solves[0].title).toBeNull();
  });

  it("is empty with no rows", () => {
    expect(buildLeaderboard([], "F")).toEqual({ fetched_at: "F", skipped: 0, users: [] });
  });
});
```

- [ ] **Step 2: Run to verify failure**

Run: `npx vitest run tests/functions/leaderboard.test.ts`
Expected: FAIL, cannot resolve `functions/api/routes/leaderboard.ts`.

- [ ] **Step 3: Create `functions/api/routes/leaderboard.ts`**

```ts
// GET /leaderboard: the public, cached, CORS-open ranking of GitHub users by the problems they solved on the shared
// ledger (docs/superpowers/specs/2026-12-04-leaderboard-design.md). Only accepted Lean submissions from labs with a
// verified GitHub identity count. `buildLeaderboard` is a pure function of one SQL join so it can be unit-tested.
import { Hono } from "hono";
import type { Env } from "../auth.ts";
import type { Db } from "../db.ts";

export const LEADERBOARD_TTL_S = 60;

export type Outcome = "formal" | "partial" | "reproof" | "known";
export const OUTCOMES: readonly Outcome[] = ["formal", "partial", "reproof", "known"];

export interface SolveRow {
  submission_id: string; problem_id: string; accepted_at: string | null;
  fidelity_verdict: string | null; novelty_verdict: string | null; archive_pr: string | null;
  lab_id: string; github_id: number | string | null; github_login: string | null; github_avatar: string | null;
  slug: string | null; title: string | null; source_url: string | null; poster_github_id: number | string | null;
}

export interface Solve {
  submission_id: string; problem_id: string; slug: string | null; title: string | null; source_url: string | null;
  outcome: Outcome; accepted_at: string; archive_pr: string | null; self_posted: boolean;
}

export interface LeaderboardUser {
  rank: number; github_id: number; login: string; avatar: string; labs: number;
  formal: number; partial: number; reproof: number; known: number; self_posted: number;
  first_accepted_at: string; last_accepted_at: string; solves: Solve[];
}

export interface Leaderboard { fetched_at: string; skipped: number; users: LeaderboardUser[] }

/** The spec's outcome table; null for any pair outside it (should not occur after acceptance). */
export function classify(fidelity: string | null, novelty: string | null): Outcome | null {
  if (novelty === "known") return "known";
  if (novelty === "independent_reproof") return fidelity === "pass" || fidelity === "partial" ? "reproof" : null;
  if (novelty === "new") return fidelity === "pass" ? "formal" : fidelity === "partial" ? "partial" : null;
  return null;
}

const cmp = (a: string, b: string) => (a < b ? -1 : a > b ? 1 : 0);

export function buildLeaderboard(rows: SolveRow[], fetchedAt: string): Leaderboard {
  let skipped = 0;
  const byUser = new Map<number, LeaderboardUser & { labIds: Set<string> }>();
  for (const r of rows) {
    if (r.github_id === null || r.github_id === undefined || r.github_login === null) continue; // unlinked lab: filtered in SQL too
    const outcome = classify(r.fidelity_verdict, r.novelty_verdict);
    if (!outcome || !r.accepted_at) { skipped++; continue; }
    const gid = Number(r.github_id);
    let u = byUser.get(gid);
    if (!u) {
      u = { rank: 0, github_id: gid, login: r.github_login, avatar: r.github_avatar ?? "", labs: 0, formal: 0, partial: 0, reproof: 0, known: 0, self_posted: 0,
        first_accepted_at: r.accepted_at, last_accepted_at: r.accepted_at, solves: [], labIds: new Set() };
      byUser.set(gid, u);
    }
    const selfPosted = r.poster_github_id !== null && r.poster_github_id !== undefined && Number(r.poster_github_id) === gid;
    u[outcome]++;
    if (selfPosted) u.self_posted++;
    u.labIds.add(r.lab_id);
    if (r.accepted_at < u.first_accepted_at) u.first_accepted_at = r.accepted_at;
    if (r.accepted_at > u.last_accepted_at) u.last_accepted_at = r.accepted_at;
    u.solves.push({ submission_id: r.submission_id, problem_id: r.problem_id, slug: r.slug ?? null, title: r.title ?? null, source_url: r.source_url ?? null,
      outcome, accepted_at: r.accepted_at, archive_pr: r.archive_pr ?? null, self_posted: selfPosted });
  }
  const users = [...byUser.values()].map(({ labIds, ...u }) => ({ ...u, labs: labIds.size }));
  for (const u of users) u.solves.sort((a, b) => cmp(b.accepted_at, a.accepted_at) || cmp(a.submission_id, b.submission_id));
  users.sort((a, b) => b.formal - a.formal || b.partial - a.partial || b.reproof - a.reproof || b.known - a.known
    || cmp(a.first_accepted_at, b.first_accepted_at) || cmp(a.login.toLowerCase(), b.login.toLowerCase()));
  users.forEach((u, i) => { u.rank = i + 1; });
  return { fetched_at: fetchedAt, skipped, users };
}

/** One row per accepted Lean submission from a linked lab, with the problem and its poster's identity. */
export const LEADERBOARD_SQL = `
  SELECT s.id AS submission_id, s.problem_id, s.accepted_at, s.fidelity_verdict, s.novelty_verdict, s.archive_pr,
         s.lab_id, l.github_id, l.github_login, l.github_avatar,
         p.canonical_slug AS slug, p.title, p.source_url, pl.github_id AS poster_github_id
  FROM submissions s
  JOIN labs l ON l.id = s.lab_id
  JOIN problems p ON p.id = s.problem_id
  LEFT JOIN labs pl ON pl.id = p.created_by
  WHERE s.kind = 'lean' AND s.accepted_at IS NOT NULL AND l.github_id IS NOT NULL
  ORDER BY s.accepted_at DESC, s.id
  LIMIT 5000`;

export class LeaderboardCache {
  ttlS = LEADERBOARD_TTL_S;
  private cached: { at: number; body: Leaderboard } | null = null;

  clear(): void { this.cached = null; }

  async get(db: Db): Promise<Leaderboard> {
    const now = performance.now() / 1000;
    if (this.cached === null || now - this.cached.at >= this.ttlS) {
      const rows = (await db.all(LEADERBOARD_SQL)) as SolveRow[];   // accepted_at arrives as ISO text (db.ts type parser)
      const body = buildLeaderboard(rows, new Date().toISOString().replace(/\.\d{3}Z$/, "+00:00"));
      this.cached = { at: now, body };
    }
    return this.cached.body;
  }
}

export function leaderboardRoutes(db: Db, cache: LeaderboardCache): Hono<Env> {
  const r = new Hono<Env>();
  r.get("/leaderboard", async (c) => {
    const body = await cache.get(db);
    c.header("Cache-Control", `public, max-age=${LEADERBOARD_TTL_S}`);
    c.header("Access-Control-Allow-Origin", "*");
    return c.json(body as any);
  });
  return r;
}
```

Note on `github_id`: `db.ts` already parses bigint (OID 20) to a JS number, so `Number()` is a no-op there and a safety net elsewhere.

- [ ] **Step 4: Run the pure tests**

Run: `npx vitest run tests/functions/leaderboard.test.ts`
Expected: PASS.

- [ ] **Step 5: Wire the route and the test hook in `functions/api/app.ts`**

- `import { LeaderboardCache, leaderboardRoutes } from "./routes/leaderboard.ts";`
- `App` interface: add `leaderboard: LeaderboardCache;`
- in `createApp`: `const leaderboard = new LeaderboardCache();`
- test hook body becomes:
  ```ts
      if (b.ttl !== undefined) { board.ttlS = Number(b.ttl); leaderboard.ttlS = Number(b.ttl); }
      if (b.clear) { board.clear(); leaderboard.clear(); }
      return c.json({ ok: true, ttl: board.ttlS });
  ```
- after the board route: `app.route("/", leaderboardRoutes(db, leaderboard));`
- return `{ hono: app, archive, board, leaderboard }`.

- [ ] **Step 6: Write the HTTP contract test**

Create `tests/api/test_leaderboard.py`:

```python
"""GET /leaderboard: public, cached, CORS-open ranking of GitHub users by accepted Lean submissions."""
import json
from .conftest import gh

P = {"statement_verbatim": "Is every even integer greater than 2 the sum of two primes?", "source_citation": "Goldbach 1742",
     "title": "Goldbach conjecture", "local_slug": "goldbach", "source_key": "wiki:Goldbach_conjecture"}

def _register(client, i, login):
    r = client.post("/labs", json={"name": login, "accept_licence": True, "github_token": gh(i, login)})
    assert r.status_code == 201, r.text
    j = r.json(); return {"id": j["lab_id"], "headers": {"Authorization": f"Bearer {j['key']}"}}

def _problem(client, lab, slug, title):
    r = client.post("/problems", json={**P, "local_slug": slug, "source_key": f"wiki:{slug}", "title": title, "confirm_new": True}, headers=lab["headers"])
    assert r.status_code in (200, 201), r.text
    return r.json()["problem_id"]

def _accepted(db, pid, lab, fidelity, novelty, when, kind="lean"):
    return str(db.one("""INSERT INTO submissions(problem_id, lab_id, kind, claimed_status, manifest, worker_state, build_verdict,
                           fidelity_verdict, novelty_verdict, accepted_at, archive_pr)
                         VALUES (%s,%s,%s,'SOLVED_FORMAL','{}','done','pass',%s,%s,%s,'https://github.com/TRBF/kogaion/pull/1') RETURNING id""",
                      (pid, lab["id"], kind, fidelity, novelty, when))["id"])

def test_leaderboard_is_public_cached_and_ranked(client, db):
    client.app.state.board_ttl = 0
    ada, bob, carl = _register(client, 11, "ada"), _register(client, 12, "bob"), _register(client, 11, "ada")   # carl is ada's second lab
    p1, p2, p3 = _problem(client, ada, "one", "One"), _problem(client, bob, "two", "Two"), _problem(client, ada, "three", "Three")
    s1 = _accepted(db, p1, ada, "pass", "new", "2026-12-01T10:00:00+00:00")          # ada: formal, self-posted
    s2 = _accepted(db, p2, carl, "partial", "new", "2026-12-02T10:00:00+00:00")      # ada's other lab: partial
    s3 = _accepted(db, p3, bob, "pass", "known", "2026-12-03T10:00:00+00:00")        # bob: known
    _accepted(db, p3, bob, "pass", "new", "2026-12-04T10:00:00+00:00", kind="informal")   # informal: never counts
    db.exec("INSERT INTO submissions(problem_id, lab_id, kind, claimed_status, manifest, worker_state, build_verdict, fidelity_verdict) VALUES (%s,%s,'lean','PARTIAL','{}','done','pass','fail')", (p1, bob["id"]))
    r = client.get("/leaderboard")
    assert r.status_code == 200 and r.headers["access-control-allow-origin"] == "*" and r.headers["cache-control"] == "public, max-age=60"
    d = r.json()
    assert set(d) == {"fetched_at", "skipped", "users"} and d["fetched_at"].endswith("+00:00") and d["skipped"] == 0
    assert [(u["rank"], u["login"], u["github_id"], u["labs"], u["formal"], u["partial"], u["reproof"], u["known"], u["self_posted"]) for u in d["users"]] == \
           [(1, "ada", 11, 2, 1, 1, 0, 0, 1), (2, "bob", 12, 1, 0, 0, 0, 1, 0)]
    a = d["users"][0]
    assert a["avatar"].endswith("/u/11?v=4") and a["first_accepted_at"] == "2026-12-01T10:00:00+00:00" and a["last_accepted_at"] == "2026-12-02T10:00:00+00:00"
    assert [(s["submission_id"], s["slug"], s["outcome"], s["self_posted"]) for s in a["solves"]] == [(s2, "two", "partial", False), (s1, "one", "formal", True)]
    assert a["solves"][0]["archive_pr"].startswith("https://github.com/") and "summary" not in json.dumps(d)
    assert d["users"][1]["solves"][0]["submission_id"] == s3

def test_leaderboard_is_cached_for_the_ttl_and_omits_unlinked_labs(client, db, lab):
    ada = _register(client, 21, "ada")
    pid = _problem(client, ada, "one", "One")
    _accepted(db, pid, lab, "pass", "new", "2026-12-01T10:00:00+00:00")        # `lab` fixture has no GitHub identity
    assert client.get("/leaderboard").json()["users"] == []                     # default TTL: fills the cache
    _accepted(db, pid, ada, "pass", "new", "2026-12-02T10:00:00+00:00")
    assert client.get("/leaderboard").json()["users"] == []                     # still cached
    client.app.state.board_ttl = 0
    assert [u["login"] for u in client.get("/leaderboard").json()["users"]] == ["ada"]

def test_leaderboard_rejects_writes(client):
    assert client.post("/leaderboard", json={}).status_code == 405
```

- [ ] **Step 7: Run the contract test and the whole API suite**

Run: `.venv-api/bin/python -m pytest tests/api/test_leaderboard.py -q && .venv-api/bin/python -m pytest tests/api -q && npm test`
Expected: PASS. If `POST /problems` with `confirm_new` returns 409 for near-duplicate titles, change the titles to distinct words.

- [ ] **Step 8: Commit**

```bash
git add functions/api/routes/leaderboard.ts functions/api/app.ts tests/functions/leaderboard.test.ts tests/api/test_leaderboard.py
git commit -m "api: GET /leaderboard, GitHub users ranked by accepted solves

Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>"
```

---

### Task 5: Snapshot script writes `site/data/leaderboard.json`

**Files:**
- Modify: `scripts/shared_snapshot.py`
- Create: `site/data/leaderboard.json`
- Modify: `.github/workflows/shared-snapshot.yml` (git add line), `.github/workflows/check.yml` (paths-ignore)
- Test: `tests/test_shared_snapshot.py`

**Interfaces:**
- Produces: `OUT_LEADERBOARD` constant; `main()` writes both files, prints `changed` when either moved.

- [ ] **Step 1: Write the failing tests**

In `tests/test_shared_snapshot.py`, add after `SUBS`:

```python
LB = {"fetched_at": "2026-12-02T12:00:00+00:00", "skipped": 0, "users": [
    {"rank": 1, "github_id": 1, "login": "ada", "avatar": "https://a/1", "labs": 1, "formal": 1, "partial": 0, "reproof": 0, "known": 0, "self_posted": 0,
     "first_accepted_at": "2026-12-01T10:00:00+00:00", "last_accepted_at": "2026-12-01T10:00:00+00:00",
     "solves": [{"submission_id": "s1", "problem_id": "p1", "slug": "alpha", "title": "Alpha", "source_url": "https://e/1", "outcome": "formal",
                 "accepted_at": "2026-12-01T10:00:00+00:00", "archive_pr": None, "self_posted": False}]}]}
```

Change the `env` fixture so `fake_get` serves the leaderboard too and the second output path is patched:

```python
@pytest.fixture
def env(tmp_path, monkeypatch):
    out = tmp_path / "shared.json"; out_lb = tmp_path / "leaderboard.json"
    monkeypatch.setattr(ss, "OUT", str(out)); monkeypatch.setattr(ss, "OUT_LEADERBOARD", str(out_lb))
    monkeypatch.setenv("KOGAION_SNAPSHOT_KEY", "k")
    calls = {"fail": False, "seen": [], "lb": LB}
    def fake_get(api, key, path):
        calls["seen"].append((api, key, path))
        if calls["fail"]: raise ss.urllib.error.URLError("down")
        return PROBLEMS if path == "problems" else SUBS if path == "submissions" else calls["lb"]
    monkeypatch.setattr(ss, "get", fake_get)
    return out, calls
```

Append tests:

```python
def test_main_writes_the_leaderboard_next_to_the_board(env, capsys):
    out, calls = env
    assert ss.main() == 0 and capsys.readouterr().out.strip() == "changed"
    lb = json.loads((out.parent / "leaderboard.json").read_text())
    assert lb["users"][0]["login"] == "ada" and lb["fetched_at"] and ("x", "k", "leaderboard") not in calls["seen"]
    assert [c[2] for c in calls["seen"]] == ["problems", "submissions", "leaderboard"]

def test_leaderboard_change_alone_is_a_change(env, capsys):
    out, calls = env
    ss.main(); capsys.readouterr()
    assert ss.main() == 0 and capsys.readouterr().out.strip() == "unchanged"
    calls["lb"] = {**LB, "users": []}
    assert ss.main() == 0 and capsys.readouterr().out.strip() == "changed"
    assert json.loads((out.parent / "leaderboard.json").read_text())["users"] == []

def test_leaderboard_failure_keeps_both_files(env, capsys):
    out, calls = env
    ss.main(); before = (out.read_text(), (out.parent / "leaderboard.json").read_text()); calls["fail"] = True
    with pytest.raises(SystemExit):
        ss.main()
    assert (out.read_text(), (out.parent / "leaderboard.json").read_text()) == before
```

- [ ] **Step 2: Run to verify failure**

Run: `.venv/bin/python -m pytest tests/test_shared_snapshot.py -q`
Expected: FAIL, `shared_snapshot has no attribute OUT_LEADERBOARD`.

- [ ] **Step 3: Implement**

In `scripts/shared_snapshot.py`:

- docstring first line becomes `Write site/data/shared.json and site/data/leaderboard.json from the shared ledger. Standard library only.` and add a line: `The leaderboard (GET /leaderboard, public) is stored as the API returns it; "changed" is printed when either file moved.`
- after `OUT = ...` add `OUT_LEADERBOARD = os.path.join(ROOT, "site", "data", "leaderboard.json")`
- add after `_write_atomic`:

```python
def _leaderboard(doc, fetched_at):
    """The API's leaderboard, verbatim except fetched_at (set here so both files share one timestamp)."""
    if not isinstance(doc, dict) or not isinstance(doc.get("users"), list):
        raise ValueError("leaderboard: unexpected shape")
    return {"fetched_at": fetched_at, "skipped": int(doc.get("skipped") or 0), "users": doc["users"]}

def _refresh(path, new):
    """Write `new` unless the previous file matches it (ignoring fetched_at) and is younger than REFRESH_HOURS. Returns True when written."""
    old = _read(path)
    if isinstance(old, dict) and _strip(old) == _strip(new) and _age_hours(old.get("fetched_at")) < REFRESH_HOURS:
        return False
    _write_atomic(path, new)
    return True
```

- replace the body of `main` from `try:` to the end with:

```python
    try:
        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        problems, submissions = get(api, key, "problems"), get(api, key, "submissions")
        new = build(problems, submissions, fetched_at)
        lb = _leaderboard(get(api, key, "leaderboard"), fetched_at)
    except (urllib.error.URLError, TimeoutError, OSError, ValueError, KeyError, TypeError, AttributeError, http.client.HTTPException) as e:
        sys.exit(f"snapshot failed, previous files kept: {e}")
    changed = _refresh(out, new)
    changed = _refresh(a.out_leaderboard or OUT_LEADERBOARD, lb) or changed
    print("changed" if changed else "unchanged"); return 0
```

- add the argument `ap.add_argument("--out-leaderboard", default=None, dest="out_leaderboard", help="leaderboard output file (default: site/data/leaderboard.json)")`.

Create `site/data/leaderboard.json`:

```json
{"fetched_at": null, "skipped": 0, "users": []}
```

In `.github/workflows/shared-snapshot.yml` change `git add site/data/shared.json` to `git add site/data/shared.json site/data/leaderboard.json` and the header comment's file mention to `site/data/shared.json and site/data/leaderboard.json`. In `.github/workflows/check.yml` add `- "site/data/leaderboard.json"` under `paths-ignore` with the same comment.

- [ ] **Step 4: Run the tests**

Run: `.venv/bin/python -m pytest tests/test_shared_snapshot.py tests/api/test_board.py -q`
Expected: PASS (`test_board_equals_what_the_snapshot_script_builds` still imports `build` unchanged).

- [ ] **Step 5: Commit**

```bash
git add scripts/shared_snapshot.py site/data/leaderboard.json .github/workflows/shared-snapshot.yml .github/workflows/check.yml tests/test_shared_snapshot.py
git commit -m "snapshot: also commit site/data/leaderboard.json

Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>"
```

---

### Task 6: Client device flow (`register`, `link-github`)

**Files:**
- Modify: `scripts/kogaion_sync.py`, `scripts/ledger.py:557`
- Test: `tests/test_kogaion_sync.py`

**Interfaces:**
- Produces: `GITHUB_OAUTH_CLIENT_ID` (module constant, env override `KOGAION_GITHUB_CLIENT_ID`), `github_device_token(client_id=None, out=print) -> str | None`, `cmd_register(api_url, name, accept, token=None)`, `cmd_link_github(token=None)`, CLI `register` (unchanged flags) and `link-github`.

- [ ] **Step 1: Teach `FakeApi` the GitHub endpoints and write the tests**

In `tests/test_kogaion_sync.py`, inside `FakeApi.__call__` right after `path = ...` add:

```python
        if url.startswith("https://github.com/login/device/code"):
            return 200, {"device_code": "dev-1", "user_code": "ABCD-1234", "verification_uri": "https://github.com/login/device", "interval": 0, "expires_in": 30}
        if url.startswith("https://github.com/login/oauth/access_token"):
            self.polls = getattr(self, "polls", 0) + 1
            return (200, {"access_token": "gho_fake", "token_type": "bearer", "scope": ""}) if self.polls >= 2 else (200, {"error": "authorization_pending"})
        if method == "POST" and path == "labs/github/link":
            return 200, {"lab_id": "11111111-2222-3333-4444-555555555555", "github_login": "ada"}
```

Add to `FakeApi.__init__`: `self.polls = 0`.

Replace `test_register_writes_config_and_prints_key_once` and add tests:

```python
def test_register_runs_the_device_flow_and_sends_the_token(home, capsys, monkeypatch):
    tmp, fake = home
    monkeypatch.setattr(ks, "GITHUB_OAUTH_CLIENT_ID", "Iv1.test")
    assert ks.main(["register", "--api", "https://api.example.test", "--name", "alpha", "--accept-licence"]) == 0
    out = capsys.readouterr().out
    assert "https://github.com/login/device" in out and "ABCD-1234" in out
    labs = [c for c in fake.calls if c[0] == "POST" and c[1].endswith("/labs")]
    assert labs[0][2] == {"name": "alpha", "accept_licence": True, "github_token": "gho_fake"}
    assert fake.polls == 2
    cfg = ks.load_config()
    assert cfg["api_url"] == "https://api.example.test" and cfg["lab_key"] == "k" * 43
    assert "k" * 43 in out and "gho_fake" not in (tmp / ".kogaion" / "lab.toml").read_text()
    assert (tmp / ".kogaion" / "lab.toml").stat().st_mode & 0o077 == 0

def test_register_without_a_client_id_explains_and_exits(home, capsys, monkeypatch):
    monkeypatch.setattr(ks, "GITHUB_OAUTH_CLIENT_ID", ""); monkeypatch.delenv("KOGAION_GITHUB_CLIENT_ID", raising=False)
    assert ks.main(["register", "--api", "https://x", "--name", "a", "--accept-licence"]) == 1
    assert "KOGAION_GITHUB_CLIENT_ID" in capsys.readouterr().out

def test_device_flow_stops_on_denial_and_expiry(home, capsys, monkeypatch):
    tmp, fake = home
    monkeypatch.setattr(ks, "TRANSPORT", lambda m, url, b, h, raw: (200, {"device_code": "d", "user_code": "U", "verification_uri": "https://g", "interval": 0, "expires_in": 1})
                        if "device/code" in url else (200, {"error": "access_denied", "error_description": "The user denied the request"}))
    assert ks.github_device_token("Iv1.test") is None and "access_denied" in capsys.readouterr().out
    monkeypatch.setattr(ks, "TRANSPORT", lambda m, url, b, h, raw: (200, {"device_code": "d", "user_code": "U", "verification_uri": "https://g", "interval": 5, "expires_in": 10})
                        if "device/code" in url else (200, {"error": "authorization_pending"}))
    assert ks.github_device_token("Iv1.test") is None and "expired" in capsys.readouterr().out

def test_link_github_posts_the_token_with_the_lab_key(home, capsys, monkeypatch):
    tmp, fake = home
    monkeypatch.setattr(ks, "GITHUB_OAUTH_CLIENT_ID", "Iv1.test")
    ks.main(["register", "--api", "https://api.example.test", "--name", "alpha", "--accept-licence"]); fake.polls = 0; capsys.readouterr()
    assert ks.main(["link-github"]) == 0
    link = [c for c in fake.calls if c[1].endswith("/labs/github/link")]
    assert link[0][2] == {"github_token": "gho_fake"} and fake.last_headers["Authorization"] == "Bearer " + "k" * 43
    assert "linked to GitHub user ada" in capsys.readouterr().out

def test_link_github_without_config_is_a_noop(home, capsys):
    assert ks.main(["link-github"]) == 0 and "no .kogaion/lab.toml" in capsys.readouterr().out
```

Note `fake.last_headers` is set on every call; the link call is the last one in that test.

- [ ] **Step 2: Run to verify failure**

Run: `.venv/bin/python -m pytest tests/test_kogaion_sync.py -q -k "register or device or link_github"`
Expected: FAIL (`GITHUB_OAUTH_CLIENT_ID` missing, `link-github` unknown).

- [ ] **Step 3: Implement in `scripts/kogaion_sync.py`**

After `NO_CONFIG_MSG` add:

```python
# GitHub OAuth App for the device flow (public client id; device flow needs no secret). The owner pastes the App's id
# here; a fork or self-hosted ledger can override it with KOGAION_GITHUB_CLIENT_ID.
GITHUB_OAUTH_CLIENT_ID = os.environ.get("KOGAION_GITHUB_CLIENT_ID", "")
GITHUB_DEVICE_URL = "https://github.com/login/device/code"
GITHUB_TOKEN_URL = "https://github.com/login/oauth/access_token"
GITHUB_GRANT = "urn:ietf:params:oauth:grant-type:device_code"
```

Replace `cmd_register` with:

```python
def github_device_token(client_id=None, out=print):
    """GitHub device flow (RFC 8628) with an empty scope: prints the code and URL, polls until the user approves.
    Returns the access token, or None after printing why. The token is never written to disk."""
    cid = client_id or GITHUB_OAUTH_CLIENT_ID
    if not cid:
        out("github: no OAuth client id. The lab owner sets GITHUB_OAUTH_CLIENT_ID in scripts/kogaion_sync.py; "
            "a self-hosted ledger sets KOGAION_GITHUB_CLIENT_ID in the environment.")
        return None
    hdr = {"Accept": "application/json", "Content-Type": "application/json"}
    st, j = TRANSPORT("POST", GITHUB_DEVICE_URL, {"client_id": cid, "scope": ""}, hdr, None)
    if st != 200 or not isinstance(j, dict) or "device_code" not in j:
        out(f"github: device flow could not start: {st} {j}"); return None
    out(f"Open {j['verification_uri']} and enter the code {j['user_code']} to prove your GitHub identity.")
    interval = max(0, int(j.get("interval", 5))); expires = int(j.get("expires_in", 900))
    for _ in range(max(1, expires // max(interval, 1))):
        SLEEP(interval)
        st, t = TRANSPORT("POST", GITHUB_TOKEN_URL, {"client_id": cid, "device_code": j["device_code"], "grant_type": GITHUB_GRANT}, hdr, None)
        t = t if isinstance(t, dict) else {}
        if st == 200 and t.get("access_token"):
            return t["access_token"]
        err = t.get("error")
        if err == "authorization_pending":
            continue
        if err == "slow_down":
            interval += 5; continue
        out(f"github: {err or st}: {t.get('error_description', '')}".rstrip(": ")); return None
    out("github: device code expired before it was approved; run the command again"); return None

def cmd_register(api_url, name, accept, token=None):
    if not accept:
        print("register: you must pass --accept-licence (results you submit are published under the repo licence)")
        return 2
    token = token or github_device_token()
    if not token:
        return 1
    status, j = TRANSPORT("POST", f"{api_url.rstrip('/')}/labs", {"name": name, "accept_licence": True, "github_token": token}, {"Content-Type": "application/json"}, None)
    if status != 201:
        print(f"register failed: {status} {j}")
        return 1
    _write_config(api_url, j["key"], j["lab_id"])
    print(f"registered lab {j['lab_id']}\nkey (shown once, saved to {CONFIG_PATH.relative_to(ROOT)}): {j['key']}")
    return 0

def cmd_link_github(token=None):
    """Attach (or replace) the GitHub identity of an already registered lab."""
    cfg = load_config()
    if not cfg:
        print(NO_CONFIG_MSG); return 0
    token = token or github_device_token()
    if not token:
        return 1
    status, j = request("POST", "labs/github/link", {"github_token": token}, cfg=cfg)
    if status != 200:
        print(f"link-github failed: {status} {j}"); return 1
    print(f"lab {j['lab_id']} linked to GitHub user {j['github_login']}")
    return 0
```

In `main`: the no-config guard tuple becomes `("sync", "submit", "review", "link-github")`; add `sub.add_parser("link-github")` after the `register` parser; add before `if args.cmd == "status-shared":`:

```python
    if args.cmd == "link-github":
        return cmd_link_github()
```

In `scripts/ledger.py` line 557 the tuple becomes `('register','sync','submit','review','status-shared','link-github')`, and add to the usage docstring near line 18: `  ledger.py link-github                                       # attach your GitHub identity to an existing lab (leaderboard)`.

- [ ] **Step 4: Run the client tests**

Run: `.venv/bin/python -m pytest tests/test_kogaion_sync.py tests/test_ledger_status_inflight.py -q`
Expected: PASS. Any other test in the file that calls `register` through `FakeApi` now also exercises the device flow (polls twice, interval 0) and must still pass; if one asserts the exact `fake.calls` list, extend its expectation with the two GitHub calls.

- [ ] **Step 5: Commit**

```bash
git add scripts/kogaion_sync.py scripts/ledger.py tests/test_kogaion_sync.py
git commit -m "client: GitHub device flow at register; link-github for existing labs

Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>"
```

---

### Task 7: The `/leaderboard/` page

**Files:**
- Modify: `site/lib/shared.ts`, `site/app/globals.css`, `site/app/layout.tsx:41-47`, `site/app/ledger/page.tsx`, `.github/workflows/pages.yml:46`
- Create: `site/components/Leaderboard.tsx`, `site/app/leaderboard/page.tsx`

**Interfaces:**
- Consumes: `site/data/leaderboard.json` (Task 5 shape), `fmtDate` and `humanTitle` from `site/lib/data.ts`, `safeUrl` from `site/lib/shared.ts`, `SharedBadge` unchanged.
- Produces: `LEADERBOARD_URL`, `leaderboardSnapshot: Leaderboard`, types `Leaderboard`, `LeaderboardUser`, `Solve`.

- [ ] **Step 1: Types and snapshot in `site/lib/shared.ts`**

After the `BOARD_URL` line add:

```ts
// Shape written by scripts/shared_snapshot.py from GET /leaderboard (functions/api/routes/leaderboard.ts).
export type Outcome = "formal" | "partial" | "reproof" | "known";
export type Solve = { submission_id: string; problem_id: string; slug: string | null; title: string | null; source_url: string | null; outcome: Outcome; accepted_at: string; archive_pr: string | null; self_posted: boolean };
export type LeaderboardUser = { rank: number; github_id: number; login: string; avatar: string; labs: number; formal: number; partial: number; reproof: number; known: number; self_posted: number; first_accepted_at: string; last_accepted_at: string; solves: Solve[] };
export type Leaderboard = { fetched_at: string | null; skipped: number; users: LeaderboardUser[] };
export const LEADERBOARD_URL = "https://api.kogaion-lab.com/leaderboard";
export const leaderboardSnapshot: Leaderboard = leaderboardRaw as Leaderboard;
export const OUTCOME_LABEL: Record<Outcome, string> = { formal: "formal", partial: "partial", reproof: "reproof", known: "known result" };
export const OUTCOME_MEANING: Record<Outcome, string> = {
  formal: "Kernel-checked proof of the full statement, new to the literature.",
  partial: "Kernel-checked proof of a weaker statement, new to the literature.",
  reproof: "Kernel-checked proof of a result already known; an independent reproof.",
  known: "Correct, but the result was already in the literature.",
};
```

and at the top, next to the `sharedRaw` import: `import leaderboardRaw from "@/data/leaderboard.json";`.

- [ ] **Step 2: The client component `site/components/Leaderboard.tsx`**

```tsx
"use client";
import { useEffect, useState } from "react";
import Link from "next/link";
import { fmtDate } from "@/lib/data";
import { OUTCOME_LABEL, OUTCOME_MEANING, safeUrl, type Leaderboard as Data, type LeaderboardUser } from "@/lib/shared";

type Source = "snapshot" | "live" | "unreachable";
type Props = { initial: Data; url: string; localSlugs: string[]; localTitles: Record<string, string> };

const FETCH_TIMEOUT_MS = 20000;

function hhmm(iso: string | null): string {
  if (!iso) return "";
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return "";
  return `${fmtDate(iso)} ${String(d.getUTCHours()).padStart(2, "0")}:${String(d.getUTCMinutes()).padStart(2, "0")} UTC`;
}

function ghUrl(login: string): string | null {
  return /^[A-Za-z0-9-]{1,39}$/.test(login) ? `https://github.com/${login}` : null;
}

export default function Leaderboard({ initial, url, localSlugs, localTitles }: Props) {
  const [data, setData] = useState<Data>(initial);
  const [source, setSource] = useState<Source>("snapshot");
  const [open, setOpen] = useState<number | null>(null);

  useEffect(() => {
    const ctl = new AbortController();
    const timer = setTimeout(() => ctl.abort(), FETCH_TIMEOUT_MS);
    fetch(url, { signal: ctl.signal, headers: { Accept: "application/json" } })
      .then((r) => (r.ok ? r.json() : Promise.reject(new Error(String(r.status)))))
      .then((d: Data) => {
        if (!d || !Array.isArray(d.users)) throw new Error("shape");
        setData(d); setSource("live");
      })
      .catch(() => setSource("unreachable"))
      .finally(() => clearTimeout(timer));
    return () => { ctl.abort(); clearTimeout(timer); };
  }, [url]);

  const local = new Set(localSlugs);
  const title = (s: { slug: string | null; title: string | null; problem_id: string }) => (s.slug && localTitles[s.slug]) || s.title || s.slug || s.problem_id.slice(0, 8);

  const row = (u: LeaderboardUser) => {
    const gh = ghUrl(u.login);
    const avatar = safeUrl(u.avatar);
    const isOpen = open === u.github_id;
    return (
      <>
        <tr key={u.github_id} className={isOpen ? "is-open" : undefined}>
          <td className="mono num">{u.rank}</td>
          <td className="lb__user">
            {avatar && <img className="lb__avatar" src={avatar} alt="" width={24} height={24} loading="lazy" />}
            {gh ? <a href={gh} rel="noopener">{u.login}</a> : <span>{u.login}</span>}
            {u.labs > 1 && <span className="mono muted" title="labs registered under this GitHub account"> · {u.labs} labs</span>}
          </td>
          <td className="mono num">{u.formal}</td>
          <td className="mono num">{u.partial}</td>
          <td className="mono num">{u.reproof}</td>
          <td className="mono num">{u.known}</td>
          <td className="mono">{fmtDate(u.last_accepted_at)}</td>
          <td>
            <button type="button" className="chip mono" aria-expanded={isOpen} onClick={() => setOpen(isOpen ? null : u.github_id)}>
              {isOpen ? "hide" : `${u.solves.length} solved`}
            </button>
          </td>
        </tr>
        {isOpen && (
          <tr key={`${u.github_id}-solves`} className="lb__solves">
            <td colSpan={8}>
              <ul className="lb__list">
                {u.solves.map((s) => {
                  const src = safeUrl(s.source_url);
                  const pr = safeUrl(s.archive_pr);
                  const here = s.slug && local.has(s.slug);
                  return (
                    <li key={s.submission_id}>
                      <span className="chip mono" title={OUTCOME_MEANING[s.outcome]}>{OUTCOME_LABEL[s.outcome] ?? s.outcome}</span>
                      {here ? <Link href={`/p/${s.slug}/`}>{title(s)}</Link> : src ? <a href={src} rel="noopener nofollow">{title(s)}</a> : <span>{title(s)}</span>}
                      <span className="mono muted">{fmtDate(s.accepted_at)}</span>
                      {pr && <a className="mono" href={pr} rel="noopener">pull request ↗</a>}
                      {s.self_posted && <span className="mono muted" title="this user registered the problem too">own problem</span>}
                    </li>
                  );
                })}
              </ul>
            </td>
          </tr>
        )}
      </>
    );
  };

  return (
    <div className="board lb">
      <p className="board__state mono muted">
        {source === "live" && <><span className="badge mono">live</span> fetched from the API {hhmm(data.fetched_at)}</>}
        {source === "snapshot" && <><span className="badge mono">snapshot</span> as of {hhmm(data.fetched_at) || "an unknown time"}; fetching the live board…</>}
        {source === "unreachable" && <><span className="badge badge--warn mono">snapshot</span> as of {hhmm(data.fetched_at) || "an unknown time"}; the live board could not be reached</>}
      </p>
      <div className="sub__scroll" role="region" aria-label="Leaderboard" tabIndex={0}>
        <table className="sub board__tbl lb__tbl">
          <thead>
            <tr>
              <th scope="col" className="num">#</th><th scope="col">GitHub user</th>
              <th scope="col" className="num" title={OUTCOME_MEANING.formal}>formal</th>
              <th scope="col" className="num" title={OUTCOME_MEANING.partial}>partial</th>
              <th scope="col" className="num" title={OUTCOME_MEANING.reproof}>reproof</th>
              <th scope="col" className="num" title={OUTCOME_MEANING.known}>known</th>
              <th scope="col">last solve</th><th scope="col">problems</th>
            </tr>
          </thead>
          <tbody>
            {data.users.map(row)}
            {data.users.length === 0 && <tr><td colSpan={8} className="muted">Nobody has an accepted solve yet. Register a lab with your GitHub account and submit a Lean proof.</td></tr>}
          </tbody>
        </table>
      </div>
    </div>
  );
}
```

Add to `site/app/globals.css` (end of file):

```css
/* leaderboard */
.lb__user { display: flex; align-items: center; gap: 8px; white-space: nowrap; }
.lb__avatar { border-radius: 50%; width: 24px; height: 24px; }
.lb__solves td { padding-top: 0; }
.lb__list { list-style: none; margin: 0; padding: 4px 0 12px 0; display: grid; gap: 6px; }
.lb__list li { display: flex; flex-wrap: wrap; gap: 10px; align-items: baseline; font-size: 14px; }
```

- [ ] **Step 3: The page `site/app/leaderboard/page.tsx`**

```tsx
import type { Metadata } from "next";
import Link from "next/link";
import Leaderboard from "@/components/Leaderboard";
import { LEADERBOARD_URL, leaderboardSnapshot } from "@/lib/shared";
import { ledger, REPO, humanTitle } from "@/lib/data";

export const metadata: Metadata = {
  title: "Leaderboard",
  description: "GitHub users ranked by the open problems they solved on the kogaion shared ledger: kernel-checked Lean proofs that passed the build, statement-fidelity and novelty reviews.",
  alternates: { canonical: "/leaderboard/" },
};

const SPEC = `${REPO}/blob/main/docs/superpowers/specs/2026-12-04-leaderboard-design.md`;

export default function LeaderboardPage() {
  const localSlugs = ledger.problems.map((p) => p.slug);
  const localTitles: Record<string, string> = {};
  for (const p of ledger.problems) localTitles[p.slug] = humanTitle(p);
  return (
    <section className="wrap section ledger">
      <div className="section__head">
        <span className="eyebrow">the leaderboard</span>
        <div>
          <h1>Who solved what.</h1>
          <p className="lede" style={{ marginTop: 12 }}>
            Every lab registers with a GitHub account. A solve counts when one of that user's labs submits a Lean proof that the shared ledger rebuilds, checks against the original statement, and finds new. Nothing else moves the board.
          </p>
        </div>
      </div>
      <Leaderboard initial={leaderboardSnapshot} url={LEADERBOARD_URL} localSlugs={localSlugs} localTitles={localTitles} />
      <p className="after muted">
        Rank is by formal proofs, then partial results, then independent reproofs, then known results, then who got there first. Informal submissions and anything still under review count for nothing. The rules are in the <a href={SPEC} rel="noopener">design spec ↗</a>; the <Link href="/ledger/">ledger</Link> shows every problem and submission. The raw board is <a href={LEADERBOARD_URL} rel="noopener">{LEADERBOARD_URL.replace("https://", "")}</a>, JSON, no key needed.
      </p>
    </section>
  );
}
```

- [ ] **Step 4: Nav and cross-link**

In `site/app/layout.tsx` after `<Link href="/ledger/">ledger</Link>` add `<Link href="/leaderboard/">leaderboard</Link>`.

In `site/app/ledger/page.tsx`, in the `after` paragraph, before `The raw board is`, add: `Who solved what, by GitHub user, is the <Link href="/leaderboard/">leaderboard</Link>. ` and add `import Link from "next/link";` at the top.

In `.github/workflows/pages.yml` replace the assertion step with:

```yaml
      - name: The ledger and leaderboard pages are in the export
        run: |
          test -s out/ledger/index.html && grep -q 'id="main"' out/ledger/index.html
          test -s out/leaderboard/index.html && grep -q 'id="main"' out/leaderboard/index.html
```

(The `out/` path here is relative to the `site` working directory as the existing step uses it; keep whatever `working-directory` the step already has.)

- [ ] **Step 5: Build the site**

Run: `cd site && npm ci && npm run build && test -s out/leaderboard/index.html && grep -c 'Who solved what' out/leaderboard/index.html`
Expected: build succeeds, prints `1` or more. Open `out/leaderboard/index.html` in a browser to eyeball the empty state.

If the `@/data/leaderboard.json` import fails type-checking, add `"resolveJsonModule": true` to `site/tsconfig.json` (it is already there for `shared.json`).

- [ ] **Step 6: Commit**

```bash
git add site/lib/shared.ts site/components/Leaderboard.tsx site/app/leaderboard/page.tsx site/app/layout.tsx site/app/ledger/page.tsx site/app/globals.css .github/workflows/pages.yml
git commit -m "site: /leaderboard/ page, snapshot first then live

Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>"
```

---

### Task 8: Docs and owner steps

**Files:**
- Modify: `docs/RUNNING.md:167-174`, `docs/SELF-HOSTING.md` (the registration section), `docs/OPS.md` (owner steps)

- [ ] **Step 1: RUNNING.md**

Replace the paragraph after the command block (line 174) with:

```
`register` opens GitHub's device flow: it prints a URL and a code, you approve in the browser, and the lab is tied
to your GitHub account (public profile only, no scopes). That identity is what the public leaderboard ranks
(https://kogaion-lab.com/leaderboard/); a lab registered before this existed links with `scripts/ledger.py link-github`.
Without `.kogaion/lab.toml` every command above is a no-op. Your local `ledger.jsonl` is never overwritten. Only
OPEN/IN_PROGRESS/STALLED milestones and explicit submissions leave your machine; candidates never do. See
`docs/superpowers/specs/2026-12-01-shared-ledger-design.md` and `docs/superpowers/specs/2026-12-04-leaderboard-design.md`.
```

- [ ] **Step 2: SELF-HOSTING.md**

Where the document lists the server's environment variables, add:

```
- `KOGAION_GITHUB_USERS_STUB=1`: replaces the GitHub user lookup with a stub that accepts `token:<id>:<login>`. For
  the test suite only; never set it on a server anyone else can reach, since it lets a caller pick any identity.
- Labs that register against your server run GitHub's device flow with the client id in `scripts/kogaion_sync.py`
  (`GITHUB_OAUTH_CLIENT_ID`) or `KOGAION_GITHUB_CLIENT_ID`; create your own OAuth App with "Device flow" enabled and
  tell your labs the id. The server itself needs no GitHub credentials for this: it only calls `GET /user` with the
  token the lab sends.
```

- [ ] **Step 3: OPS.md**

Add a section:

```
## Leaderboard

`GET /leaderboard` is public and cached 60 s; `scripts/shared_snapshot.py` commits `site/data/leaderboard.json`
next to the board snapshot. Owner steps after deploy:

1. GitHub → Settings → Developer settings → OAuth Apps → New. Any name and homepage; enable **Device flow**. Paste
   the Client ID into `GITHUB_OAUTH_CLIENT_ID` in `scripts/kogaion_sync.py` and commit. No client secret is used.
2. Run `scripts/ledger.py link-github` once with the maintainer lab's `.kogaion/lab.toml` so the owner's accepted
   submissions appear under their GitHub login.
3. `neon deploy` as usual; the schema change is additive and applies on the function's first request.
```

- [ ] **Step 4: Full test run**

Run: `.venv/bin/python -m pytest tests -q && .venv/bin/python scripts/lint_ledger.py && npm test && .venv-api/bin/python -m pytest tests/api -q`
Expected: all green; lint prints `0 error(s)`.

- [ ] **Step 5: Commit**

```bash
git add docs/RUNNING.md docs/SELF-HOSTING.md docs/OPS.md
git commit -m "docs: leaderboard, device-flow registration, owner steps

Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>"
```

---

## After the plan

Open a PR from `leaderboard` to `main` titled "Leaderboard: GitHub users ranked by accepted solves". Before merging, the owner must do OPS.md step 1 (the OAuth App client id), because once merged every new registration requires a token and an empty client id makes `register` print instructions and exit 1. Deploy with `neon deploy`, then step 2.
