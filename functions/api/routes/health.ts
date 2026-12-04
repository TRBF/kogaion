import { Hono } from "hono";
import type { Env } from "../auth.ts";
import type { Db } from "../db.ts";
import type { Archive } from "../archive.ts";

export function healthRoutes(db: Db, archive: Archive): Hono<Env> {
  const r = new Hono<Env>();

  r.get("/health", async (c) => {
    // only Lean submissions are ever leased by the worker; informal ones stay 'queued' for maintainer review
    const q = (await db.one(`SELECT count(*) AS depth, COALESCE(EXTRACT(EPOCH FROM (now() - min(created_at))),0) AS oldest
                             FROM submissions WHERE worker_state='queued' AND kind='lean'`))!;
    const hb = await db.one("SELECT EXTRACT(EPOCH FROM (now()-seen_at)) AS age FROM worker_heartbeat WHERE id=1");
    const pending = await archive.countDue(db);
    if (pending) archive.schedule(db); // retry pending/failed archive PRs off the probe
    return c.json({
      db: "ok", queue_depth: Number(q.depth), oldest_queued_age_s: Math.trunc(Number(q.oldest)),
      worker_last_seen_s: hb ? Math.trunc(Number(hb.age)) : null, archive_pending: pending,
    });
  });

  r.get("/toolchain", async (c) => {
    const hb = await db.one("SELECT lean, mathlib_rev FROM worker_heartbeat WHERE id=1");
    return c.json(hb ?? { lean: null, mathlib_rev: null });
  });

  return r;
}
