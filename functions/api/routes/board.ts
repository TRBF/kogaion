// GET /board: the public, cached, CORS-open view of the shared ledger that the website reads.
//
// `buildBoard` mirrors scripts/shared_snapshot.py:build on purpose and tests/api/test_board.py checks that the two
// agree, so GET /board and the committed snapshot are interchangeable for the site. Keep the two in step.
import { Hono } from "hono";
import type { Env } from "../auth.ts";
import type { Db, Row } from "../db.ts";
import { liveClaimsByProblem, problemSummary } from "./problems.ts";
import { FULL_FIELDS, PUBLIC_WHERE, publicRow } from "./submissions.ts";

export const BOARD_TTL_S = 60; // one database pass per minute at most, however many readers the website has

function flags(acc: Row): string[] {
  // the shared ledger v1 rejects native_decide outright, so there is no axiom flag (no ofReduceBool) to carry
  return acc.novelty === "independent_reproof" ? ["independent_reproof"] : [];
}

/** problems: problemSummary() rows (any role's view); submissions: publicRow() rows (the lab view). */
export function buildBoard(problems: Row[], submissions: Row[], fetchedAt: string) {
  const probs = problems.map((p) => {
    const acc = p.accepted;
    return {
      id: p.id, slug: p.canonical_slug ?? null, title: p.title ?? null, source_key: p.source_key ?? null,
      source_url: p.source_url ?? null, status: p.status, live_claims: p.live_claims ?? 0,
      claims: p.claims ?? [], assessment: p.assessment ?? null,
      accepted: !acc ? null : { lab: acc.lab ?? null, summary: acc.summary ?? null, novelty: acc.novelty ?? null, fidelity: acc.fidelity ?? null, flags: flags(acc) },
    };
  });
  // submitter prose (summary) is deliberately not copied: the site shows structured fields only for unreviewed rows
  const subs = submissions.map((s) => ({
    id: s.id, problem_id: s.problem_id, lab: s.lab, kind: s.kind, claimed_status: s.claimed_status,
    created_at: s.created_at, accepted_at: s.accepted_at ?? null,
    gates: { build: s.build_verdict ?? null, fidelity: s.fidelity_verdict ?? null, novelty: s.novelty_verdict ?? null },
    worker_state: s.worker_state ?? null, archive_pr: s.archive_pr ?? null,
  }));
  const cmp = (a: string, b: string) => (a < b ? -1 : a > b ? 1 : 0);
  probs.sort((a, b) => cmp(a.slug ?? "", b.slug ?? "") || cmp(a.id, b.id));
  subs.sort((a, b) => cmp(b.created_at, a.created_at));
  return { fetched_at: fetchedAt, problems: probs, submissions: subs };
}

export class BoardCache {
  ttlS = BOARD_TTL_S;
  private cached: { at: number; body: unknown } | null = null;

  clear(): void { this.cached = null; }

  async get(db: Db): Promise<unknown> {
    const now = performance.now() / 1000;
    if (this.cached === null || now - this.cached.at >= this.ttlS) {
      const rows = await db.all("SELECT p.id FROM problems p JOIN problem_status ps ON ps.problem_id=p.id ORDER BY p.created_at DESC LIMIT 2000");
      const claims = await liveClaimsByProblem(db);
      const problems: Row[] = [];
      for (const r of rows) problems.push((await problemSummary(db, String(r.id), claims))!);
      const subs = await db.all(`SELECT ${FULL_FIELDS} FROM submissions s JOIN labs l ON l.id=s.lab_id WHERE ${PUBLIC_WHERE} ORDER BY s.created_at DESC LIMIT 500`);
      const pub: Row[] = [];
      for (const s of subs) pub.push(await publicRow(db, s));
      const body = buildBoard(problems, pub, new Date().toISOString().replace(/\.\d{3}Z$/, "+00:00"));
      this.cached = { at: now, body };
    }
    return this.cached.body;
  }
}

export function boardRoutes(db: Db, cache: BoardCache): Hono<Env> {
  const r = new Hono<Env>();
  r.get("/board", async (c) => {
    const body = await cache.get(db);
    c.header("Cache-Control", `public, max-age=${BOARD_TTL_S}`);
    c.header("Access-Control-Allow-Origin", "*");
    return c.json(body as any);
  });
  return r;
}
