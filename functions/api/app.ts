// The shared ledger API as a Hono app. `createApp` wires the database, the archive bot and the routes; index.ts is the
// Neon Functions entry, bin/serve.ts the plain Node server used by the tests and for self-hosting.
import { Hono } from "hono";
import type { Context } from "hono";
import { Archive } from "./archive.ts";
import type { Background } from "./archive.ts";
import type { Env } from "./auth.ts";
import type { Db } from "./db.ts";
import { ApiError, INVALID_ID_BODY, isDataError } from "./errors.ts";
import { GitHubUsers } from "./github.ts";
import type { GitHubApp, GitHubClient, GitHubUserLookup } from "./github.ts";
import { BoardCache, boardRoutes } from "./routes/board.ts";
import { claimsRoutes } from "./routes/claims.ts";
import { healthRoutes } from "./routes/health.ts";
import { labsRoutes } from "./routes/labs.ts";
import type { PeerIp } from "./routes/labs.ts";
import { LeaderboardCache, leaderboardRoutes } from "./routes/leaderboard.ts";
import { problemsRoutes } from "./routes/problems.ts";
import { submissionsRoutes } from "./routes/submissions.ts";
import { workerRoutes } from "./routes/worker.ts";

export const MAX_JSON_BODY = 256 * 1024; // every route but the gzip upload, which enforces its own 3 MiB cap
export const VERDICT_BODY_LIMIT = 1_310_720; // 1.25 MiB: /worker/verdict carries a Lean build log up to 1,000,000 chars

export interface AppOptions {
  db: Db;
  github?: GitHubApp | { client(): GitHubClient } | null;
  /** runs a promise after the response: waitUntil on Neon, a collector in tests, fire-and-forget on a plain server */
  background?: Background;
  /** the socket peer address when the runtime exposes it (registration rate limit fallback) */
  peerIp?: PeerIp;
  /** test-only endpoints (POST /__test/board_ttl); never enabled in a deployment */
  testHooks?: boolean;
  /** awaited before every request: the schema check (Db.ready) */
  ready?: () => Promise<unknown>;
  /** resolves registration tokens to GitHub users; defaults to the real lookup. bin/serve.ts passes
   *  githubUsersFromEnv(), which substitutes the stub when KOGAION_GITHUB_USERS_STUB=1 (tests only). */
  githubUsers?: GitHubUserLookup;
}

export interface App {
  hono: Hono<Env>;
  archive: Archive;
  board: BoardCache;
  leaderboard: LeaderboardCache;
}

/** Refuse request bodies over the per-route limit before any handler (or budget charge) runs. A body without
 *  Content-Length (chunked) is refused too, since its size is unknown up front. `POST /submissions` is exempt here
 *  because its own Content-Length check (and its larger gzip cap) applies instead. */
function bodyCap(c: Context<any>): Response | null {
  const key = `${c.req.method} ${c.req.path}`;
  if (key === "POST /submissions") return null;
  const limit = key === "POST /worker/verdict" ? VERDICT_BODY_LIMIT : MAX_JSON_BODY;
  const cl = c.req.header("content-length"), te = c.req.header("transfer-encoding");
  let tooBig = false;
  if (cl !== undefined) tooBig = !/^\d+$/.test(cl) || Number(cl) > limit;
  else if (te !== undefined) tooBig = true;
  if (!tooBig) return null;
  c.header("Connection", "close"); // the body is never read: do not let a keep-alive peer continue on this socket
  return c.json({ error: "payload_too_large", detail: `request body must be at most ${limit} bytes with a Content-Length`, retry: false }, 413);
}

function routePattern(path: string): RegExp {
  return new RegExp("^" + path.replace(/[.*+?^${}()|[\]\\]/g, "\\$&").replace(/:[A-Za-z_]+/g, "[^/]+") + "$");
}

export function createApp(opts: AppOptions): App {
  const { db } = opts;
  const background: Background = opts.background ?? ((p) => { p.catch(() => {}); });
  const archive = new Archive(opts.github ?? null, background);
  const board = new BoardCache();
  const leaderboard = new LeaderboardCache();
  const users = opts.githubUsers ?? new GitHubUsers();
  const app = new Hono<Env>();

  app.onError((e, c) => {
    if (e instanceof ApiError) {
      // an early refusal leaves the request body unread: close the connection so a keep-alive peer cannot
      // have the rest of that body parsed as its next request
      if (e.status === 411 || e.status === 413) c.header("Connection", "close");
      return c.json(e.body(), e.status as any);
    }
    if (isDataError(e)) {
      console.warn(`rejecting malformed id or timestamp: ${(e as Error).message}`);
      return c.json(INVALID_ID_BODY, 400);
    }
    console.error(`unhandled error on ${c.req.method} ${c.req.path}: ${e instanceof Error ? e.stack ?? e.message : String(e)}`);
    return c.json({ error: "internal_error", detail: "internal server error", retry: true }, 500);
  });

  app.use("*", async (c, next) => {
    if (opts.ready) await opts.ready();
    const refused = bodyCap(c);
    if (refused) return refused;
    await next();
  });

  if (opts.testHooks) {
    app.post("/__test/board_ttl", async (c) => {
      const b = await c.req.json<{ ttl?: number; clear?: boolean }>();
      if (b.ttl !== undefined) { board.ttlS = Number(b.ttl); leaderboard.ttlS = Number(b.ttl); }
      if (b.clear) { board.clear(); leaderboard.clear(); }
      return c.json({ ok: true, ttl: board.ttlS });
    });
  }

  app.route("/", healthRoutes(db, archive));
  app.route("/", labsRoutes(db, opts.peerIp, users));
  app.route("/", problemsRoutes(db));
  app.route("/", claimsRoutes(db));
  app.route("/", submissionsRoutes(db, archive));
  app.route("/", workerRoutes(db, archive));
  app.route("/", boardRoutes(db, board));
  app.route("/", leaderboardRoutes(db, leaderboard));

  // FastAPI-compatible 404 / 405 bodies: a known path with another method is 405, anything else 404
  const known = app.routes.filter((r) => r.method !== "ALL" && !r.path.startsWith("/__test")).map((r) => ({ method: r.method, re: routePattern(r.path) }));
  app.notFound((c) => {
    const path = c.req.path;
    if (known.some((r) => r.re.test(path))) return c.json({ detail: "Method Not Allowed" }, 405);
    return c.json({ detail: "Not Found" }, 404);
  });

  return { hono: app, archive, board, leaderboard };
}
