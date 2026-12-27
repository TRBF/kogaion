// Neon Functions entry point for the shared ledger API (slug `api`). The pool is created once per isolate; each isolate
// checks once that the schema is current (applying it if not) and every request waits for that. Archive PRs run after the response
// through waitUntil. DATABASE_URL is injected by Neon; GITHUB_APP_ID / GITHUB_APP_PRIVATE_KEY / GITHUB_REPO are the
// function's own env (neon.ts); without them the archive bot is disabled and accepted results stay on the board only.
import { attachDatabasePool, waitUntil } from "@neon/functions";
import { createApp } from "./app.ts";
import { Db, databaseUrl } from "./db.ts";
import { appFromEnv, GitHubUsers } from "./github.ts";

const db = new Db(databaseUrl(), 4);
attachDatabasePool(db.pool);

db.ready().catch(() => {}); // start before the first request; a failure is logged there and retried by the next request

const app = createApp({
  db,
  github: appFromEnv(),
  background: (p) => waitUntil(p.catch(() => {})),
  ready: () => db.ready(),
  githubUsers: new GitHubUsers(), // production never uses the stub, whatever the env says
});

export default app.hono;
