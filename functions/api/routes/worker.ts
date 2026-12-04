import { Hono } from "hono";
import { requireRole } from "../auth.ts";
import type { Env } from "../auth.ts";
import type { Db } from "../db.ts";
import { ApiError } from "../errors.ts";
import { jsonBody, z } from "../validate.ts";
import type { Archive } from "../archive.ts";
import { archiveAfterGate, tryAccept } from "./submissions.ts";

export const LEASE_MINUTES = 45;
export const MAX_LEASES = 3;
export const BUILD_VERDICT = /^(pass|fail:(build|checker|missing_theorem|axioms|timeout|oom|payload))$/;

const Heartbeat = z.object({ lean: z.string().max(80), mathlib_rev: z.string().max(120) });

const Verdict = z.object({
  id: z.string(),
  lease_token: z.string(),
  build_verdict: z.string().regex(BUILD_VERDICT),
  toolchain: z.string().max(200),
  checked_statement: z.string().max(65536),
  axioms: z.array(z.string()),
  log: z.string().max(1_000_000),
});

async function expire(db: Db): Promise<void> {
  await db.exec(`UPDATE submissions SET worker_state = CASE WHEN lease_count >= $1 THEN 'dead' ELSE 'queued' END, lease_until=NULL
                 WHERE worker_state='building' AND lease_until < now()`, [MAX_LEASES]);
}

export function workerRoutes(db: Db, archive: Archive): Hono<Env> {
  const r = new Hono<Env>();

  r.post("/worker/lease", requireRole(db, "worker"), async (c) => {
    await expire(db);
    const row = await db.one(`UPDATE submissions SET worker_state='building', lease_until=now() + interval '${LEASE_MINUTES} minutes',
                              lease_count=lease_count+1, lease_token=gen_random_uuid()
                              WHERE id = (SELECT id FROM submissions WHERE worker_state='queued' AND kind='lean' AND payload IS NOT NULL
                                          ORDER BY created_at LIMIT 1 FOR UPDATE SKIP LOCKED)
                              RETURNING id, problem_id, manifest, payload, payload_sha256, lease_until, lease_token`);
    if (!row) return c.body(null, 204);
    return c.json({
      id: String(row.id), problem_id: String(row.problem_id), manifest: row.manifest,
      payload_b64: Buffer.from(row.payload).toString("base64"), payload_sha256: row.payload_sha256,
      lease_until: row.lease_until, lease_token: String(row.lease_token),
    });
  });

  r.post("/worker/heartbeat", requireRole(db, "worker"), async (c) => {
    const body = await jsonBody(c, Heartbeat);
    await db.exec(`INSERT INTO worker_heartbeat(id, lean, mathlib_rev, seen_at) VALUES (1,$1,$2,now())
                   ON CONFLICT (id) DO UPDATE SET lean=EXCLUDED.lean, mathlib_rev=EXCLUDED.mathlib_rev, seen_at=now()`, [body.lean, body.mathlib_rev]);
    return c.json({ ok: true });
  });

  r.post("/worker/verdict", requireRole(db, "worker"), async (c) => {
    const body = await jsonBody(c, Verdict);
    const cur = await db.one(`SELECT worker_state, build_verdict, lease_token, (lease_until > now()) AS live FROM submissions WHERE id=$1`, [body.id]);
    if (!cur) throw new ApiError(404, "not_found", "submission");
    const tokenOk = cur.lease_token !== null && String(cur.lease_token) === body.lease_token;
    if (cur.worker_state === "done" && cur.build_verdict === body.build_verdict && tokenOk) return c.json({ ok: true, accepted: false });
    if (cur.worker_state !== "building" || !cur.live || !tokenOk) throw new ApiError(409, "no_live_lease", "verdict only accepted while the lease is live");
    await db.exec(`UPDATE submissions SET worker_state='done', build_verdict=$1, toolchain=$2, checked_statement=$3, axioms=$4::jsonb,
                   build_log=$5, lease_until=NULL WHERE id=$6`,
      [body.build_verdict, body.toolchain, body.checked_statement, JSON.stringify(body.axioms), body.log, body.id]);
    const accepted = await tryAccept(db, body.id); // maintainers may have recorded both gates before the build finished
    if (accepted) await archiveAfterGate(db, body.id, archive);
    return c.json({ ok: true, accepted });
  });

  return r;
}
