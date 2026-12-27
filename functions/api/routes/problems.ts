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
  lit_check_sha: z.string().max(64).nullable().optional(),
  citation: z.string().min(3).max(500).nullable().optional(),
});

const NewCandidate = NewProblem.omit({ source_key: true, confirm_new: true, pick: true }).extend({
  source_key: z.string().regex(SOURCE_KEY, "format <erdos|kourovka|arxiv|mo|oeis|wiki|other>:<id>"),
});

const COVERAGE_SOURCE = /^[a-z0-9][a-z0-9._:/-]{0,79}$/;
const Coverage = z.object({
  source: z.string().regex(COVERAGE_SOURCE, "lowercase letters, digits and . _ : / -"),
  scanned_through: z.string().regex(/^[A-Za-z0-9#][A-Za-z0-9#._:/-]{0,59}$/, "one marker such as #1100, 21.140 or 2026-11-27"),
});

const ListQuery = z.object({ status: z.string().optional(), since: z.string().optional() });

async function alias(db: Db, labId: string, slug: string, pid: string): Promise<void> {
  await db.exec(`INSERT INTO aliases(lab_id, local_slug, problem_id) VALUES ($1,$2,$3)
                 ON CONFLICT (lab_id, local_slug) DO UPDATE SET problem_id=EXCLUDED.problem_id`, [labId, slug, pid]);
}

/** Verdicts that say "do not work on this". Each needs a citation, so the next lab can confirm it cheaply. */
export const NEGATIVE_VERDICTS: ReadonlySet<string> = new Set(["already_solved", "known", "parked", "ambiguous"]);

const round3 = (v: unknown) => (v === null || v === undefined ? null : Math.round(Number(v) * 1000) / 1000);

export type ClaimView = { lab: string; since: string };

/** Live claims grouped by problem id, in one query (pids undefined: every problem). */
export async function liveClaimsByProblem(db: Db, pids?: string[]): Promise<Record<string, ClaimView[]>> {
  const rows = await db.all(`SELECT problem_id, lab_id, started_at FROM live_claims
                             WHERE ($1::uuid[] IS NULL OR problem_id = ANY($1::uuid[])) ORDER BY started_at`, [pids ?? null]);
  const out: Record<string, ClaimView[]> = {};
  for (const c of rows) (out[String(c.problem_id)] ??= []).push({ lab: labTag(c.lab_id), since: c.started_at });
  return out;
}

export type VerdictView = { lab: string; maintainer: boolean; verdict: string; citation: string | null; at: string };

/** One summary per problem (pids undefined: all of them, newest first, at most 2000), in a fixed number of queries. */
export async function problemSummaries(db: Db, pids?: string[], filter: { status?: string | null; since?: string | null } = {}): Promise<Row[]> {
  const rows = await db.all(`SELECT p.id, p.canonical_slug, p.source_key, p.title, p.source_citation, p.source_url, p.created_at, ps.status
                             FROM problems p JOIN problem_status ps ON ps.problem_id=p.id
                             WHERE ($1::uuid[] IS NULL OR p.id = ANY($1::uuid[])) AND ($2::text IS NULL OR ps.status=$2)
                               AND ($3::timestamptz IS NULL OR p.created_at >= $3::timestamptz)
                             ORDER BY p.created_at DESC LIMIT 2000`, [pids ?? null, filter.status ?? null, filter.since ?? null]);
  const ids = rows.map((r) => String(r.id));
  const claims = await liveClaimsByProblem(db, ids);
  const by = (list: Row[]) => new Map(list.map((r) => [String(r.problem_id), r]));
  const agg = by(await db.all(`SELECT a.problem_id, percentile_cont(0.5) WITHIN GROUP (ORDER BY a.n) AS n,
                                      percentile_cont(0.5) WITHIN GROUP (ORDER BY a.t) AS t, count(*) AS labs
                               FROM assessments a JOIN labs l ON l.id=a.lab_id
                               WHERE a.problem_id = ANY($1::uuid[]) AND l.role='lab' GROUP BY a.problem_id`, [ids]));
  const maint = by(await db.all(`SELECT DISTINCT ON (a.problem_id) a.problem_id, a.n, a.t, a.lit_verdict
                                 FROM assessments a JOIN labs l ON l.id=a.lab_id
                                 WHERE a.problem_id = ANY($1::uuid[]) AND l.role='maintainer' ORDER BY a.problem_id, a.at DESC`, [ids]));
  const accepted = by(await db.all(`SELECT DISTINCT ON (s.problem_id) s.problem_id, s.id, s.summary, s.novelty_verdict, s.fidelity_verdict, s.axioms, s.lab_id, l.name
                                    FROM submissions s JOIN labs l ON l.id=s.lab_id
                                    WHERE s.problem_id = ANY($1::uuid[]) AND s.accepted_at IS NOT NULL ORDER BY s.problem_id, s.accepted_at DESC`, [ids]));
  const verdicts: Record<string, VerdictView[]> = {};
  // a disabled lab's verdicts stop counting at once; POST /labs/:id/revoke deletes them
  for (const v of await db.all(`SELECT a.problem_id, a.lab_id, l.role, a.lit_verdict, a.citation, a.at FROM assessments a JOIN labs l ON l.id=a.lab_id
                                WHERE a.problem_id = ANY($1::uuid[]) AND a.lit_verdict = ANY($2::text[]) AND l.disabled_at IS NULL
                                ORDER BY (l.role='maintainer') DESC, a.at DESC`, [ids, [...NEGATIVE_VERDICTS]])) {
    (verdicts[String(v.problem_id)] ??= []).push({ lab: labTag(v.lab_id), maintainer: v.role === "maintainer", verdict: v.lit_verdict, citation: v.citation, at: v.at });
  }
  const out: Row[] = [];
  for (const p of rows) {
    const id = String(p.id), m = maint.get(id), g = agg.get(id), acc = accepted.get(id);
    const labs = Number(g?.labs ?? 0);
    out.push({
      ...p, id, claims: claims[id] ?? [], live_claims: (claims[id] ?? []).length,
      assessment: m ? { N: round3(m.n), T: round3(m.t), labs, lit_verdict: m.lit_verdict, maintainer: true }
        : { N: round3(g?.n), T: round3(g?.t), labs, lit_verdict: null, maintainer: false },
      verdicts: verdicts[id] ?? [],
      accepted: !acc ? null : {
        submission_id: String(acc.id), summary: acc.summary, novelty: acc.novelty_verdict, fidelity: acc.fidelity_verdict,
        axioms: acc.axioms, lab: await displayName(db, String(acc.lab_id), acc.name),
      },
    });
  }
  return out;
}

/** Labs per negative verdict: what the public board shows (no lab names, no citation text). */
export function verdictCounts(verdicts: readonly VerdictView[]): Record<string, number> {
  const out: Record<string, number> = {};
  for (const v of verdicts) out[v.verdict] = (out[v.verdict] ?? 0) + 1;
  return out;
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

  // A scouted problem nobody has lit-checked. Keyed by source_key only: without one, two labs' copies cannot be matched.
  r.post("/candidates", requireRole(db, "lab", "maintainer"), async (c) => {
    const body = await jsonBody(c, NewCandidate);
    const who = me(c);
    const find = () => db.one("SELECT id FROM problems WHERE source_key=$1", [body.source_key]);
    let row = await find(), created = false;
    if (!row) {
      const dup = await db.one("SELECT id FROM problems WHERE similarity(title,$1) >= $3 OR similarity(left(statement_verbatim,300), left($2,300)) >= $3 LIMIT 1",
        [body.title, body.statement_verbatim, SIMILARITY]);
      if (dup) throw new ApiError(409, "similar_problem", "a similar problem is already on the board under another key; not added to the pool");
    }
    await charge(db, who.id, "candidates");
    if (!row) {
      row = await db.one(`INSERT INTO problems(canonical_slug, source_key, title, statement_verbatim, source_citation, source_url, created_by, candidate)
                          VALUES ($1,$2,$3,$4,$5,$6,$7,true) ON CONFLICT (source_key) DO NOTHING RETURNING id`,
        [body.local_slug, body.source_key, body.title, body.statement_verbatim, body.source_citation, body.source_url ?? null, who.id]);
      created = row !== null;
      row ??= await find(); // another lab added it in between
    }
    await alias(db, who.id, body.local_slug, String(row!.id));
    return c.json({ problem_id: String(row!.id), created }, created ? 201 : 200);
  });

  r.get("/coverage", requireRole(db, "lab", "maintainer", "worker"), async (c) => {
    const rows = await db.all(`SELECT v.source, v.lab_id, l.role, v.scanned_through, v.at FROM source_coverage v JOIN labs l ON l.id=v.lab_id
                               WHERE l.disabled_at IS NULL ORDER BY v.source, (l.role='maintainer') DESC, v.at DESC LIMIT 1000`);
    return c.json({ coverage: rows.map((v) => ({ source: v.source, lab: labTag(v.lab_id), maintainer: v.role === "maintainer", scanned_through: v.scanned_through, at: v.at })) });
  });

  r.post("/coverage", requireRole(db, "lab", "maintainer"), async (c) => {
    const body = await jsonBody(c, Coverage);
    await charge(db, me(c).id, "writes");
    await db.exec(`INSERT INTO source_coverage(source, lab_id, scanned_through) VALUES ($1,$2,$3)
                   ON CONFLICT (source, lab_id) DO UPDATE SET scanned_through=EXCLUDED.scanned_through, at=now()`, [body.source, me(c).id, body.scanned_through]);
    return c.json({ ok: true });
  });

  r.get("/problems", requireRole(db, "lab", "maintainer", "worker"), async (c) => {
    const q = query(c, ListQuery);
    const out = await problemSummaries(db, undefined, q);
    const aliases: Record<string, string> = {};
    for (const a of await db.all("SELECT local_slug, problem_id FROM aliases WHERE lab_id=$1", [me(c).id])) aliases[a.local_slug] = String(a.problem_id);
    return c.json({ problems: out, aliases });
  });

  r.get("/problems/:pid", requireRole(db, "lab", "maintainer", "worker"), async (c) => {
    const pid = c.req.param("pid");
    const p = (await problemSummaries(db, [pid]))[0];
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
    if (NEGATIVE_VERDICTS.has(body.lit_verdict ?? "") && !body.citation?.trim()) {
      throw new ApiError(400, "citation_required", `lit_verdict ${body.lit_verdict} needs a citation (URL or reference)`);
    }
    await charge(db, me(c).id, "writes");
    await db.exec(`INSERT INTO assessments(problem_id, lab_id, n, t, lit_verdict, local_status, lit_check_sha, citation, at)
                   VALUES ($1,$2,$3,$4,$5,$6,$7,$8,now())
                   ON CONFLICT (problem_id, lab_id) DO UPDATE SET n=EXCLUDED.n, t=EXCLUDED.t, lit_verdict=EXCLUDED.lit_verdict,
                   local_status=EXCLUDED.local_status, lit_check_sha=EXCLUDED.lit_check_sha, citation=EXCLUDED.citation, at=now()`,
      [body.problem_id, me(c).id, body.N, body.T, body.lit_verdict ?? null, body.local_status ?? null, body.lit_check_sha ?? null, body.citation ?? null]);
    // only an "open" verdict lifts a problem out of the pool; clients before issue #15 send it as "OPEN (high)"
    if (/^open\b/i.test(body.lit_verdict ?? "")) await db.exec("UPDATE problems SET candidate=false WHERE id=$1 AND candidate", [body.problem_id]);
    return c.json({ ok: true });
  });

  return r;
}
