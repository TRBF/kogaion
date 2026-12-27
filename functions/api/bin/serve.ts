// Plain Node server for the API: the test suite and self-hosting (docs/SELF-HOSTING.md). Reads DATABASE_URL, applies the
// schema, then listens on PORT (default 8080). KOGAION_TEST_HOOKS=1 enables the test-only endpoints; never set it in
// production. KOGAION_GITHUB_USERS_STUB=1 replaces the GitHub user lookup with a stub ("token:<id>:<login>"); tests
// only, never in production. Prints "listening <port>" once ready.
//   node functions/api/bin/serve.ts
import { serve } from "@hono/node-server";
import { getConnInfo } from "@hono/node-server/conninfo";
import { createApp } from "../app.ts";
import { Db, databaseUrl } from "../db.ts";
import { appFromEnv, githubUsersFromEnv } from "../github.ts";

const db = new Db(databaseUrl(), 4);
await db.ensureSchema();
const app = createApp({
  db,
  github: appFromEnv(),
  peerIp: (c) => getConnInfo(c).remote.address,
  testHooks: process.env.KOGAION_TEST_HOOKS === "1",
  githubUsers: githubUsersFromEnv(),
});
const port = Number(process.env.PORT ?? 8080);
const host = process.env.HOST ?? "0.0.0.0";
serve({ fetch: app.hono.fetch, port, hostname: host }, (info) => {
  console.log(`listening ${info.port}`);
});
