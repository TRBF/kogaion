import { Hono } from "hono";
import { LIVE_CLAIMS, charge, me, requireRole } from "../auth.ts";
import type { Env } from "../auth.ts";
import type { Db } from "../db.ts";
import { ApiError } from "../errors.ts";
import { jsonBody, z } from "../validate.ts";

const Claim = z.object({ problem_id: z.string() });

const EVENT_KINDS = ["round_done", "lemma", "compute_range", "stalled", "note"] as const;
const Event = z.object({
  id: z.string(),
  problem_id: z.string(),
  kind: z.enum(EVENT_KINDS),
  text: z.string().min(1).max(4096),
  payload: z.record(z.string(), z.unknown()).nullable().optional(),
  client_time: z.string().nullable().optional(),
});

export function claimsRoutes(db: Db): Hono<Env> {
  const r = new Hono<Env>();

  r.post("/claims", requireRole(db, "lab", "maintainer"), async (c) => {
    const body = await jsonBody(c, Claim);
    const who = me(c);
    if (!(await db.one("SELECT 1 AS x FROM problems WHERE id=$1", [body.problem_id]))) throw new ApiError(404, "not_found", "problem");
    const live = await db.one("SELECT id FROM live_claims WHERE problem_id=$1 AND lab_id=$2", [body.problem_id, who.id]);
    if (live) return c.json({ claim_id: String(live.id) });
    const n = Number((await db.one("SELECT count(*) AS n FROM live_claims WHERE lab_id=$1", [who.id]))!.n);
    if (n >= LIVE_CLAIMS) throw new ApiError(429, "claim_limit", `at most ${LIVE_CLAIMS} live claims; release one or let one expire`, false);
    await charge(db, who.id, "writes");
    const row = await db.one("INSERT INTO claims(problem_id, lab_id) VALUES ($1,$2) RETURNING id", [body.problem_id, who.id]);
    await db.exec("UPDATE problems SET candidate=false WHERE id=$1 AND candidate", [body.problem_id]);
    return c.json({ claim_id: String(row!.id) });
  });

  r.post("/claims/:cid/release", requireRole(db, "lab", "maintainer"), async (c) => {
    const cid = c.req.param("cid");
    const n = await db.exec("UPDATE claims SET released_at=now() WHERE id=$1 AND lab_id=$2 AND released_at IS NULL", [cid, me(c).id]);
    if (n === 0) throw new ApiError(404, "not_found", "claim not found, not yours, or already released");
    return c.json({ released: cid });
  });

  r.post("/events", requireRole(db, "lab", "maintainer"), async (c) => {
    const body = await jsonBody(c, Event);
    const who = me(c);
    const ex = await db.one("SELECT id FROM events WHERE id=$1", [body.id]);
    if (ex) return c.json({ event_id: body.id, created: false });
    if (!(await db.one("SELECT 1 AS x FROM problems WHERE id=$1", [body.problem_id]))) throw new ApiError(404, "not_found", "problem");
    const payload = body.payload === null || body.payload === undefined ? null : JSON.stringify(body.payload);
    if (payload !== null) {
      const n = Number((await db.one("SELECT pg_column_size($1::jsonb) AS n", [payload]))!.n);
      if (n > 16384) throw new ApiError(422, "payload_too_large", "payload must be at most 16 kB as stored");
    }
    await charge(db, who.id, "writes");
    await db.exec("INSERT INTO events(id, problem_id, lab_id, kind, text, payload, client_time) VALUES ($1,$2,$3,$4,$5,$6::jsonb,$7::timestamptz)",
      [body.id, body.problem_id, who.id, body.kind, body.text, payload, body.client_time ?? null]);
    if (body.kind === "round_done" && body.payload) {
      await db.exec(`UPDATE claims SET last_round_at=now() WHERE problem_id=$1 AND lab_id=$2 AND released_at IS NULL
                     AND id = (SELECT id FROM claims WHERE problem_id=$1 AND lab_id=$2 AND released_at IS NULL ORDER BY started_at DESC LIMIT 1)`,
        [body.problem_id, who.id]);
    }
    return c.json({ event_id: body.id, created: true }, 201);
  });

  return r;
}
