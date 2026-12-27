// Bearer keys, roles and the per-lab daily budgets. Keys are random 32-byte urlsafe base64 (no padding); only the
// SHA-256 of a key is stored.
import { createHash, randomBytes } from "node:crypto";
import type { Context, MiddlewareHandler } from "hono";
import type { Db } from "./db.ts";
import { ApiError } from "./errors.ts";

export const WRITES_PER_DAY = 200;
export const SUBMISSIONS_PER_DAY = 5;
export const CANDIDATES_PER_DAY = 100;
export const LIVE_CLAIMS = 5;
export const REG_PER_IP = 3;

export type Role = "lab" | "maintainer" | "worker";
export interface Me { id: string; name: string; role: Role }

export function newKey(): { key: string; hash: string } {
  const key = randomBytes(32).toString("base64url");
  return { key, hash: hashKey(key) };
}

export function hashKey(key: string): string {
  return createHash("sha256").update(key, "utf8").digest("hex");
}

async function secondsToMidnight(db: Db): Promise<number> {
  const r = await db.one("SELECT EXTRACT(EPOCH FROM (date_trunc('day', now() AT TIME ZONE 'UTC') + interval '1 day' - (now() AT TIME ZONE 'UTC'))) AS s");
  return Math.trunc(Number(r!.s));
}

export async function authenticate(db: Db, authorization: string | undefined, roles: readonly Role[]): Promise<Me> {
  const auth = authorization ?? "";
  if (!auth.startsWith("Bearer ")) throw new ApiError(401, "unauthorized", "missing bearer key");
  const row = await db.one("SELECT id, name, role, disabled_at FROM labs WHERE key_hash=$1", [hashKey(auth.slice(7))]);
  if (!row) throw new ApiError(401, "unauthorized", "unknown key");
  if (!roles.includes(row.role)) throw new ApiError(403, "forbidden", `role ${row.role} not allowed`);
  if (row.disabled_at !== null) throw new ApiError(401, "unauthorized", "disabled key");
  return { id: String(row.id), name: row.name, role: row.role };
}

export type Env = { Variables: { me: Me } };

/** Hono middleware: sets c.var.me or throws the 401/403 ApiError. */
export function requireRole(db: Db, ...roles: Role[]): MiddlewareHandler<Env> {
  return async (c, next) => {
    c.set("me", await authenticate(db, c.req.header("authorization"), roles));
    await next();
  };
}

export function me(c: Context<Env>): Me {
  return c.var.me;
}

export async function charge(db: Db, labId: string, kind: "writes" | "submissions" | "candidates"): Promise<void> {
  if (kind !== "writes" && kind !== "submissions" && kind !== "candidates") throw new Error(`charge: unknown kind ${kind}`); // interpolated into SQL below: never a caller-supplied string
  const limit = { writes: WRITES_PER_DAY, submissions: SUBMISSIONS_PER_DAY, candidates: CANDIDATES_PER_DAY }[kind];
  const row = await db.one(`INSERT INTO budgets(lab_id, day, ${kind}) VALUES ($1, (now() AT TIME ZONE 'UTC')::date, 1)
                            ON CONFLICT (lab_id, day) DO UPDATE SET ${kind} = budgets.${kind} + 1 RETURNING ${kind} AS n`, [labId]);
  if (Number(row!.n) > limit) {
    throw new ApiError(429, "budget_exceeded", `${kind} limit ${limit}/day`, true, { retry_after: await secondsToMidnight(db) });
  }
}

export async function chargeRegistration(db: Db, ip: string): Promise<void> {
  const row = await db.one(`INSERT INTO reg_budget(ip, day, n) VALUES ($1, (now() AT TIME ZONE 'UTC')::date, 1)
                            ON CONFLICT (ip, day) DO UPDATE SET n = reg_budget.n + 1 RETURNING n`, [ip]);
  if (Number(row!.n) > REG_PER_IP) {
    throw new ApiError(429, "registration_limit", `${REG_PER_IP} registrations per day`, true, { retry_after: await secondsToMidnight(db) });
  }
}

export function labTag(labId: string): string {
  return `lab-${String(labId).replace(/-/g, "").slice(0, 6)}`;
}

/** A lab's own name once it has an accepted submission, an anonymous lab-xxxxxx tag before that. */
export async function displayName(db: Db, labId: string, name: string): Promise<string> {
  const ok = await db.one("SELECT 1 AS x FROM submissions WHERE lab_id=$1 AND accepted_at IS NOT NULL LIMIT 1", [labId]);
  return ok ? name : labTag(labId);
}
