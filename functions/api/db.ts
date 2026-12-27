// Postgres access: one pg Pool per isolate (module scope in index.ts), thin one/all/exec helpers that return plain
// objects, and the schema migration under an advisory lock. Any PostgreSQL 16+ with pg_trgm and pgcrypto works.
import { createHash } from "node:crypto";
import pg from "pg";
import { SCHEMA_SQL } from "./schema.ts";

const { Pool, types } = pg;

// Timestamps come back as ISO 8601 text with a +00:00 offset, the way the Python reference serialized them
// (datetime.isoformat()): microseconds kept when present, omitted when zero. Postgres' own text form is
// "2026-12-01 20:52:07.123456+00" (offset per the session time zone; the parser normalises to UTC).
const TIMESTAMPTZ_OID = 1184;
const TS_RE = /^(\d{4})-(\d{2})-(\d{2}) (\d{2}):(\d{2}):(\d{2})(?:\.(\d{1,6}))?(?:([+-])(\d{2})(?::?(\d{2}))?(?::?(\d{2}))?)?$/;

export function isoTimestamp(pgText: string): string {
  const m = TS_RE.exec(pgText);
  if (!m) throw new Error(`unexpected timestamptz text: ${pgText}`);
  const [, Y, Mo, D, h, mi, s, frac, sign, oh, om, os] = m;
  let ms = Date.UTC(+Y, +Mo - 1, +D, +h, +mi, +s);
  if (sign) {
    const off = ((+oh) * 3600 + (+(om ?? "0")) * 60 + (+(os ?? "0"))) * 1000;
    ms -= sign === "+" ? off : -off;
  }
  const d = new Date(ms);
  const pad = (n: number, w = 2) => String(n).padStart(w, "0");
  let out = `${pad(d.getUTCFullYear(), 4)}-${pad(d.getUTCMonth() + 1)}-${pad(d.getUTCDate())}T${pad(d.getUTCHours())}:${pad(d.getUTCMinutes())}:${pad(d.getUTCSeconds())}`;
  const micros = (frac ?? "").padEnd(6, "0");
  if (frac && micros !== "000000") out += `.${micros}`;
  return out + "+00:00";
}

types.setTypeParser(TIMESTAMPTZ_OID, isoTimestamp);
// count(*) and other bigints arrive as text by default; the API only ever uses them as small integers
types.setTypeParser(20, (v: string) => Number(v));
// numeric (EXTRACT(EPOCH ...), percentile_cont over real) as a JS number
types.setTypeParser(1700, (v: string) => Number(v));

export const MIGRATE_LOCK = 727272; // advisory lock key: two isolates starting together must not race on CREATE EXTENSION/TABLE

// Errors a schema run may hit only because of what else was running: worth another attempt.
const TRANSIENT_SQLSTATES: ReadonlySet<string> = new Set(["40P01", "40001", "55P03"]); // deadlock_detected, serialization_failure, lock_not_available
const MIGRATE_ATTEMPTS = 5;

const sqlstate = (e: unknown): string => (typeof e === "object" && e !== null && "code" in e ? String((e as { code?: unknown }).code) : "");
const sleep = (ms: number) => new Promise<void>((r) => setTimeout(r, ms));

export type Row = Record<string, any>;
export type Params = readonly unknown[];

export class Db {
  pool: pg.Pool;
  constructor(connectionString: string, max = 4) {
    this.pool = new Pool({ connectionString, max, idleTimeoutMillis: 30_000, allowExitOnIdle: true });
  }

  /** Apply the schema unconditionally (bin/migrate.ts, tests). A server start goes through ensureSchema() instead. */
  async migrate(schemaSql: string = SCHEMA_SQL): Promise<void> {
    const c = await this.pool.connect();
    try {
      await c.query("BEGIN");
      // transaction-scoped, so it is released on commit or rollback and never leaks into the pool
      await c.query("SELECT pg_advisory_xact_lock($1)", [MIGRATE_LOCK]);
      await c.query(schemaSql);
      await c.query(`INSERT INTO schema_applied(id, sha256) VALUES (1, $1)
                     ON CONFLICT (id) DO UPDATE SET sha256=EXCLUDED.sha256, at=now()`, [schemaHash(schemaSql)]);
      await c.query("COMMIT");
    } catch (e) {
      await c.query("ROLLBACK").catch(() => {});
      throw e;
    } finally {
      c.release();
    }
  }

  /** Apply the schema only when the database does not already record this exact version. The DDL takes ACCESS EXCLUSIVE
   *  locks on most tables, so running it on every isolate start deadlocks with requests other isolates are serving. */
  async ensureSchema(): Promise<void> {
    for (let attempt = 1; ; attempt++) {
      if (await this.schemaCurrent()) return;
      try {
        return await this.migrate();
      } catch (e) {
        if (attempt >= MIGRATE_ATTEMPTS || !TRANSIENT_SQLSTATES.has(sqlstate(e))) throw e;
        await sleep(100 * 2 ** attempt * (0.5 + Math.random()));
      }
    }
  }

  private async schemaCurrent(): Promise<boolean> {
    try {
      return (await this.one("SELECT sha256 FROM schema_applied WHERE id=1"))?.sha256 === schemaHash(SCHEMA_SQL);
    } catch (e) {
      if (sqlstate(e) === "42P01") return false; // undefined_table: a new database, or one from before schema_applied
      throw e;
    }
  }

  private pending: Promise<void> | null = null;

  /** ensureSchema() once per isolate. A failure is reported to the requests waiting on it and then forgotten, so the
   *  next request tries again instead of the isolate answering 500 until it is evicted. */
  ready(): Promise<void> {
    this.pending ??= this.ensureSchema().catch((e) => {
      this.pending = null;
      console.error(`schema migration failed: ${e instanceof Error ? e.message : String(e)}`);
      throw e;
    });
    return this.pending;
  }

  async one(sql: string, params: Params = []): Promise<Row | null> {
    const r = await this.pool.query(sql, params as unknown[]);
    return r.rows[0] ?? null;
  }

  async all(sql: string, params: Params = []): Promise<Row[]> {
    const r = await this.pool.query(sql, params as unknown[]);
    return r.rows;
  }

  async exec(sql: string, params: Params = []): Promise<number> {
    const r = await this.pool.query(sql, params as unknown[]);
    return r.rowCount ?? 0;
  }

  async end(): Promise<void> {
    await this.pool.end();
  }
}

export function schemaHash(sql: string): string {
  return createHash("sha256").update(sql).digest("hex");
}

/** The Postgres connection string from DATABASE_URL (any PostgreSQL 16+; add sslmode=require for a remote server). */
export function databaseUrl(env: NodeJS.ProcessEnv = process.env): string {
  const dsn = env.DATABASE_URL;
  if (!dsn) throw new Error("DATABASE_URL is not set (a postgresql:// connection string)");
  // pg 8 already treats sslmode=require as verify-full and warns about it on every start; say what it does
  return dsn.replace(/([?&])sslmode=require(?=&|$)/, "$1sslmode=verify-full");
}
