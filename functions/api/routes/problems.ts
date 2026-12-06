import { Hono } from "hono";
import { charge, displayName, labTag, me, requireRole } from "../auth.ts";
import type { Env } from "../auth.ts";
import type { Db, Row } from "../db.ts";
import { ApiError } from "../errors.ts";
import { jsonBody, query, z } from "../validate.ts";

export const SOURCE_KEY = /^(erdos|kourovka|arxiv|mo|oeis|wiki|other):[A-Za-z0-9._#/-]{1,120}$/;
export const SIMILARITY = 0.45;
// A lab's local slug is a kebab-case identifier. It becomes the board's canonical_slug and is used as an object key
// downstream (the website, other labs' tooling), so names such as `__proto__` are refused here, not patched over there.
export const LOCAL_SLUG = /^[a-z0-9][a-z0-9._-]{0,119}$/;

const NewProblem = z.object({
  statement_verbatim: z.string().min(10).max(20000),
  source_citation: z.string().min(3).max(2000),
  source_url: z.string().nullable().optional(),
  source_key: z.string().nullable().optional(),
  title: z.string().min(3).max(200),
  local_slug: z.string().regex(LOCAL_SLUG, "lowercase letters, digits, . _ - ; must start with a letter or digit"),
  confirm_new: z.boolean().default(false),
  pick: z.string().nullable().optional(),
});

const Assessment = z.object({
  problem_id: z.string(),
  N: z.number().min(1).max(5),
  T: z.number().min(0).max(1),
  lit_verdict: z.string().max(40).nullable().optional(),
  local_status: z.string().max(40).nullable().optional(),
  lit_check_sha: z.string().nullable().optional(),
});

const ListQuery = z.object({ status: z.string().optional(), since: z.string().optional() });

async function alias(db: Db, labId: string, slug: string, pid: string): Promise<void> {
  await db.exec(`INSERT INTO aliases(lab_id, local_slug, problem_id) VALUES ($1,$2,$3)
                 ON CONFLICT (lab_id, local_slug) DO UPDATE SET problem_id=EXCLUDED.problem_id`, [labId, slug, pid]);
}

const round3 = (v: unknown) => (v === null || v === undefined ? null : Math.round(Number(v) * 1000) / 1000);

async function assessment(db: Db, pid: string) {
  const m = await db.one(`SELECT a.n, a.t, a.lit_verdict FROM assessments a JOIN labs l ON l.id=a.lab_id
                          WHERE a.problem_id=$1 AND l.role='maintainer'`, [pid]);
  const agg = (await db.one(`SELECT percentile_cont(0.5) WITHIN GROUP (ORDER BY n) AS n,
                                    percentile_cont(0.5) WITHIN GROUP (ORDER BY t) AS t, count(*) AS labs
                             FROM assessments a JOIN labs l ON l.id=a.lab_id WHERE a.problem_id=$1 AND l.role='lab'`, [pid]))!;
  if (m) return { N: round3(m.n), T: round3(m.t), labs: Number(agg.labs), lit_verdict: m.lit_verdict, maintainer: true };
  return { N: round3(agg.n), T: round3(agg.t), labs: Number(agg.labs), lit_verdict: null, maintainer: false };
}

export type ClaimView = { lab: string; since: string };

/** Live claims grouped by problem id, in one query (pids undefined: every problem). */
export async function liveClaimsByProblem(db: Db, pids?: string[]): Promise<Record<string, ClaimView[]>> {
  const rows = await db.all(`SELECT problem_id, lab_id, started_at FROM live_claims
                             WHERE ($1::uuid[] IS NULL OR problem_id = ANY($1::uuid[])) ORDER BY started_at`, [pids ?? null]);
  const out: Record<string, ClaimView[]> = {};
  for (const c of rows) (out[String(c.problem_id)] ??= []).push({ lab: labTag(c.lab_id), since: c.started_at });
  return out;
}

/** claims: a liveClaimsByProblem() result, so list callers fetch every claim in one query. */
export async function problemSummary(db: Db, pid: string, claims?: Record<string, ClaimView[]>): Promise<Row | null> {
  const p = await db.one(`SELECT p.id, p.canonical_slug, p.source_key, p.title, p.source_citation, p.source_url, p.created_at, ps.status
                          FROM problems p JOIN problem_status ps ON ps.problem_id=p.id WHERE p.id=$1`, [pid]);
  if (!p) return null;
  p.id = String(p.id);
  p.claims = (claims ?? (await liveClaimsByProblem(db, [p.id])))[p.id] ?? [];
  p.live_claims = p.claims.length;
  p.assessment = await assessment(db, pid);
  const acc = await db.one(`SELECT s.id, s.summary, s.claimed_status, s.novelty_verdict, s.fidelity_verdict, s.axioms, s.lab_id, l.name
                            FROM submissions s JOIN labs l ON l.id=s.lab_id
                            WHERE s.problem_id=$1 AND s.accepted_at IS NOT NULL ORDER BY s.accepted_at DESC LIMIT 1`, [pid]);
  p.accepted = !acc ? null : {
    submission_id: String(acc.id), summary: acc.summary, novelty: acc.novelty_verdict, fidelity: acc.fidelity_verdict,
    axioms: acc.axioms, lab: await displayName(db, String(acc.lab_id), acc.name),
  };
  return p;
}

export function problemsRoutes(db: Db): Hono<Env> {
  const r = new Hono<Env>();

  r.post("/problems", requireRole(db, "lab", "maintainer"), async (c) => {
    const body = await jsonBody(c, NewProblem);
    const who = me(c);
    if (body.source_key && !SOURCE_KEY.test(body.source_key)) {
      throw new ApiError(400, "invalid_source_key", "format <erdos|kourovka|arxiv|mo|oeis|wiki|other>:<id>");
    }
    if (body.pick) {
      if (!(await db.one("SELECT 1 AS x FROM problems WHERE id=$1", [body.pick]))) throw new ApiError(404, "not_found", "pick: unknown problem");
      await charge(db, who.id, "writes");
      await alias(db, who.id, body.local_slug, body.pick);
      return c.json({ problem_id: body.pick, created: false });
    }
    if (body.source_key) {
      const ex = await db.one("SELECT id FROM problems WHERE source_key=$1", [body.source_key]);
      if (ex) {
        await charge(db, who.id, "writes");
        await alias(db, who.id, body.local_slug, String(ex.id));
        return c.json({ problem_id: String(ex.id), created: false });
      }
    }
    if (!body.confirm_new) {
      const dups = await db.all(`SELECT id, title, GREATEST(similarity(title,$1), similarity(left(statement_verbatim,300), left($2,300))) AS sim
                                 FROM problems WHERE similarity(title,$1) >= $3 OR similarity(left(statement_verbatim,300), left($2,300)) >= $3
                                 ORDER BY sim DESC LIMIT 5`, [body.title, body.statement_verbatim, SIMILARITY]);
      if (dups.length) {
        throw new ApiError(409, "possible_duplicates", "pass pick=<id> or confirm_new=true", false, {
          possible_duplicates: dups.map((d) => ({ id: String(d.id), title: d.title, similarity: round3(d.sim) })),
        });
      }
    }
    await charge(db, who.id, "writes");
    const row = await db.one(`INSERT INTO problems(canonical_slug, source_key, title, statement_verbatim, source_citation, source_url, created_by)
                              VALUES ($1,$2,$3,$4,$5,$6,$7) RETURNING id`,
      [body.local_slug, body.source_key ?? null, body.title, body.statement_verbatim, body.source_citation, body.source_url ?? null, who.id]);
    await alias(db, who.id, body.local_slug, String(row!.id));
    return c.json({ problem_id: String(row!.id), created: true }, 201);
  });

  r.get("/problems", requireRole(db, "lab", "maintainer", "worker"), async (c) => {
    const q = query(c, ListQuery);
    const rows = await db.all(`SELECT p.id FROM problems p JOIN problem_status ps ON ps.problem_id=p.id
                               WHERE ($1::text IS NULL OR ps.status=$1) AND ($2::timestamptz IS NULL OR p.created_at >= $2::timestamptz)
                               ORDER BY p.created_at DESC LIMIT 2000`, [q.status ?? null, q.since ?? null]);
    const claims = await liveClaimsByProblem(db);
    const out = [];
    for (const row of rows) out.push(await problemSummary(db, String(row.id), claims));
    const aliases: Record<string, string> = {};
    for (const a of await db.all("SELECT local_slug, problem_id FROM aliases WHERE lab_id=$1", [me(c).id])) aliases[a.local_slug] = String(a.problem_id);
    return c.json({ problems: out, aliases });
  });

  r.get("/problems/:pid", requireRole(db, "lab", "maintainer", "worker"), async (c) => {
    const pid = c.req.param("pid");
    const p = await problemSummary(db, pid);
    if (!p) throw new ApiError(404, "not_found", "problem");
    p.statement_verbatim = (await db.one("SELECT statement_verbatim FROM problems WHERE id=$1", [pid]))!.statement_verbatim;
    p.events = (await db.all("SELECT id, kind, text, payload, lab_id, received_at FROM events WHERE problem_id=$1 ORDER BY received_at DESC LIMIT 50", [pid]))
      .map((e) => ({ id: String(e.id), kind: e.kind, text: e.text, payload: e.payload, lab: labTag(e.lab_id), received_at: e.received_at }));
    const a = await db.one("SELECT local_slug FROM aliases WHERE lab_id=$1 AND problem_id=$2", [me(c).id, pid]);
    p.your_slug = a ? a.local_slug : null;
    return c.json(p);
  });

  r.post("/assessments", requireRole(db, "lab", "maintainer"), async (c) => {
    const body = await jsonBody(c, Assessment);
    if (!(await db.one("SELECT 1 AS x FROM problems WHERE id=$1", [body.problem_id]))) throw new ApiError(404, "not_found", "problem");
    await charge(db, me(c).id, "writes");
    await db.exec(`INSERT INTO assessments(problem_id, lab_id, n, t, lit_verdict, local_status, lit_check_sha, at)
                   VALUES ($1,$2,$3,$4,$5,$6,$7,now())
                   ON CONFLICT (problem_id, lab_id) DO UPDATE SET n=EXCLUDED.n, t=EXCLUDED.t, lit_verdict=EXCLUDED.lit_verdict,
                   local_status=EXCLUDED.local_status, lit_check_sha=EXCLUDED.lit_check_sha, at=now()`,
      [body.problem_id, me(c).id, body.N, body.T, body.lit_verdict ?? null, body.local_status ?? null, body.lit_check_sha ?? null]);
    return c.json({ ok: true });
  });

  return r;
}
