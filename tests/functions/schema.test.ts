// Schema application on start. Every new isolate used to re-run the whole DDL, whose ACCESS EXCLUSIVE locks deadlock
// with readers in another isolate (issue #9: GET /problems answered 500, or the isolate's migration was the victim and
// it answered 500 to everything until it was evicted).
import { afterEach, beforeAll, beforeEach, describe, expect, inject, it } from "vitest";
import pg from "pg";
import { createApp } from "../../functions/api/app.ts";
import { Db } from "../../functions/api/db.ts";
import { openDb } from "./helpers.ts";

let db: Db;
let fresh: Db;

beforeAll(async () => { db = await openDb(); });
beforeEach(() => { fresh = new Db(inject("dsn"), 2); });
afterEach(async () => { await fresh.end(); });

/** A transaction that has read `submissions` and still holds its ACCESS SHARE lock, as a GET /problems does mid-query. */
async function reader(): Promise<pg.Client> {
  const c = new pg.Client({ connectionString: inject("dsn") });
  await c.connect();
  await c.query("BEGIN");
  await c.query("SELECT count(*) FROM submissions");
  return c;
}

const within = <T>(p: Promise<T>, ms: number) =>
  Promise.race([p.then(() => "done" as const), new Promise<"blocked">((r) => setTimeout(() => r("blocked"), ms))]);

describe("ensureSchema", () => {
  it("takes no table locks when the schema is already applied", async () => {
    const r = await reader();
    try {
      expect(await within(fresh.ensureSchema(), 1500)).toBe("done");
    } finally {
      await r.query("ROLLBACK"); await r.end();
    }
  });

  it("applies the schema when the recorded hash is another version's, then records it", async () => {
    await db.exec("UPDATE schema_applied SET sha256='old'");
    await db.exec("DROP VIEW problem_status");
    await fresh.ensureSchema();
    expect((await db.one("SELECT to_regclass('problem_status') IS NOT NULL AS ok"))!.ok).toBe(true);
    expect((await db.one("SELECT sha256 FROM schema_applied"))!.sha256).toMatch(/^[0-9a-f]{64}$/);
  });

  it("retries when the migration is chosen as the deadlock victim", async () => {
    let calls = 0;
    const real = fresh.migrate.bind(fresh);
    fresh.migrate = async (...a) => {
      if (++calls < 3) throw Object.assign(new Error("deadlock detected"), { code: "40P01" });
      return real(...a);
    };
    await db.exec("UPDATE schema_applied SET sha256='old'");
    await fresh.ensureSchema();
    expect(calls).toBe(3);
  });

  it("does not retry an error that is not transient", async () => {
    let calls = 0;
    fresh.migrate = async () => { calls++; throw Object.assign(new Error("syntax error"), { code: "42601" }); };
    await db.exec("UPDATE schema_applied SET sha256='old'");
    await expect(fresh.ensureSchema()).rejects.toThrow("syntax error");
    expect(calls).toBe(1);
    await db.migrate();
  });
});

describe("app readiness", () => {
  it("a failed migration fails that request only; the next one tries again", async () => {
    let calls = 0;
    const ensure = fresh.ensureSchema.bind(fresh);
    fresh.ensureSchema = async () => { if (++calls === 1) throw new Error("connection reset"); return ensure(); };
    const app = createApp({ db: fresh, ready: () => fresh.ready() });
    expect((await app.hono.request("/health")).status).toBe(500);
    expect((await app.hono.request("/health")).status).toBe(200);
    expect((await app.hono.request("/health")).status).toBe(200);
    expect(calls).toBe(2);
  });
});
