// Shared fixtures for the function tests: a migrated database, labs with keys, an in-process app with a collected
// background queue, and a thin request helper over Hono's app.request().
import { inject } from "vitest";
import { createApp } from "../../functions/api/app.ts";
import type { App } from "../../functions/api/app.ts";
import { hashKey, newKey } from "../../functions/api/auth.ts";
import type { Role } from "../../functions/api/auth.ts";
import { Db } from "../../functions/api/db.ts";
import type { GitHubClient } from "../../functions/api/github.ts";

export const TRUNCATE = "TRUNCATE labs, source_coverage, problems, aliases, assessments, claims, events, submissions, budgets, reg_budget, worker_heartbeat RESTART IDENTITY CASCADE";

let shared: Db | null = null;

export async function openDb(): Promise<Db> {
  if (!shared) {
    shared = new Db(inject("dsn"), 4);
    await shared.migrate();
  }
  return shared;
}

export async function truncate(db: Db): Promise<void> {
  await db.exec(TRUNCATE);
}

export interface Lab { id: string; key: string; headers: Record<string, string> }

export async function mkLab(db: Db, name: string, role: Role): Promise<Lab> {
  const { key, hash } = newKey();
  const row = await db.one("INSERT INTO labs(name,key_hash,role,licence_accepted_at) VALUES ($1,$2,$3,now()) RETURNING id", [name, hash, role]);
  return { id: String(row!.id), key, headers: { Authorization: `Bearer ${key}` } };
}

export { hashKey };

export interface TestApp extends App {
  /** await every background task queued so far (archive runs) */
  drain(): Promise<void>;
}

export function testApp(db: Db, github: { client(): GitHubClient } | null = null): TestApp {
  const tasks: Promise<unknown>[] = [];
  const app = createApp({ db, github, background: (p) => { tasks.push(p.catch(() => {})); }, testHooks: true });
  return {
    ...app,
    async drain() {
      while (tasks.length) await Promise.all(tasks.splice(0));
    },
  };
}

export interface ReqOptions {
  headers?: Record<string, string>;
  json?: unknown;
  body?: Uint8Array | string;
  query?: Record<string, string>;
}

export interface Res { status: number; headers: Headers; json(): Promise<any>; text(): Promise<string> }

export async function req(app: App, method: string, path: string, o: ReqOptions = {}): Promise<Res> {
  const url = new URL(path, "http://test.local");
  for (const [k, v] of Object.entries(o.query ?? {})) url.searchParams.set(k, v);
  const headers: Record<string, string> = { ...(o.headers ?? {}) };
  let body: string | Uint8Array | undefined;
  if (o.json !== undefined) {
    body = JSON.stringify(o.json);
    headers["content-type"] ??= "application/json";
  } else if (o.body !== undefined) {
    body = typeof o.body === "string" ? o.body : new Uint8Array(o.body);
  }
  if (body !== undefined) headers["content-length"] ??= String(typeof body === "string" ? Buffer.byteLength(body) : (body as Uint8Array).byteLength);
  const r = await app.hono.request(url.toString(), { method, headers, body });
  return { status: r.status, headers: r.headers, json: () => r.json(), text: () => r.text() };
}

export const manifest = (extra: Record<string, unknown> = {}) =>
  Buffer.from(JSON.stringify({ theorems: ["Foo.bar"], bounded_computation: false, slug: "p1", lean_dir: "lean/", ...extra })).toString("base64");

export const P = {
  statement_verbatim: "Is every even integer greater than 2 the sum of two primes?",
  source_citation: "Goldbach, letter to Euler, 1742", title: "Goldbach conjecture",
  local_slug: "goldbach", source_key: "wiki:Goldbach_conjecture",
};

export async function problem(app: App, lab: Lab, slug = "p1", title?: string): Promise<string> {
  const body = { ...P, local_slug: slug, source_key: `other:${slug}`, title: title ?? `Problem ${slug}`, confirm_new: true };
  const r = await req(app, "POST", "/problems", { json: body, headers: lab.headers });
  return (await r.json()).problem_id;
}
