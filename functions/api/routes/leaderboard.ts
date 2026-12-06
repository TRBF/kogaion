// GET /leaderboard: the public, cached, CORS-open ranking of GitHub users by the problems they solved on the shared
// ledger (docs/superpowers/specs/2026-12-04-leaderboard-design.md). Only accepted Lean submissions from labs with a
// verified GitHub identity count. `buildLeaderboard` is a pure function of one SQL join so it can be unit-tested.
import { Hono } from "hono";
import type { Env } from "../auth.ts";
import type { Db } from "../db.ts";

export const LEADERBOARD_TTL_S = 60;

export type Outcome = "formal" | "partial" | "reproof" | "known";
export const OUTCOMES: readonly Outcome[] = ["formal", "partial", "reproof", "known"];

export interface SolveRow {
  submission_id: string; problem_id: string; accepted_at: string | null;
  fidelity_verdict: string | null; novelty_verdict: string | null; archive_pr: string | null;
  lab_id: string; github_id: number | string | null; github_login: string | null; github_avatar: string | null;
  slug: string | null; title: string | null; source_url: string | null; poster_github_id: number | string | null;
}

export interface Solve {
  submission_id: string; problem_id: string; slug: string | null; title: string | null; source_url: string | null;
  outcome: Outcome; accepted_at: string; archive_pr: string | null; self_posted: boolean;
}

export interface LeaderboardUser {
  rank: number; github_id: number; login: string; avatar: string; labs: number;
  formal: number; partial: number; reproof: number; known: number; self_posted: number;
  first_accepted_at: string; last_accepted_at: string; solves: Solve[];
}

export interface Leaderboard { fetched_at: string; skipped: number; users: LeaderboardUser[] }

/** The spec's outcome table; null for any pair outside it (should not occur after acceptance). */
export function classify(fidelity: string | null, novelty: string | null): Outcome | null {
  if (novelty === "known") return fidelity === "pass" || fidelity === "partial" ? "known" : null;
  if (novelty === "independent_reproof") return fidelity === "pass" || fidelity === "partial" ? "reproof" : null;
  if (novelty === "new") return fidelity === "pass" ? "formal" : fidelity === "partial" ? "partial" : null;
  return null;
}

const cmp = (a: string, b: string) => (a < b ? -1 : a > b ? 1 : 0);

export function buildLeaderboard(rows: SolveRow[], fetchedAt: string): Leaderboard {
  let skipped = 0;
  const byUser = new Map<number, LeaderboardUser & { labIds: Set<string> }>();
  for (const r of rows) {
    if (r.github_id === null || r.github_id === undefined || r.github_login === null) continue; // unlinked lab: filtered in SQL too
    const outcome = classify(r.fidelity_verdict, r.novelty_verdict);
    if (!outcome || !r.accepted_at) { skipped++; continue; }
    const gid = Number(r.github_id);
    let u = byUser.get(gid);
    if (!u) {
      u = { rank: 0, github_id: gid, login: r.github_login, avatar: r.github_avatar ?? "", labs: 0, formal: 0, partial: 0, reproof: 0, known: 0, self_posted: 0,
        first_accepted_at: r.accepted_at, last_accepted_at: r.accepted_at, solves: [], labIds: new Set() };
      byUser.set(gid, u);
    }
    const selfPosted = r.poster_github_id !== null && r.poster_github_id !== undefined && Number(r.poster_github_id) === gid;
    u[outcome]++;
    if (selfPosted) u.self_posted++;
    u.labIds.add(r.lab_id);
    if (r.accepted_at < u.first_accepted_at) u.first_accepted_at = r.accepted_at;
    if (r.accepted_at > u.last_accepted_at) u.last_accepted_at = r.accepted_at;
    u.solves.push({ submission_id: r.submission_id, problem_id: r.problem_id, slug: r.slug ?? null, title: r.title ?? null, source_url: r.source_url ?? null,
      outcome, accepted_at: r.accepted_at, archive_pr: r.archive_pr ?? null, self_posted: selfPosted });
  }
  const users = [...byUser.values()].map(({ labIds, ...u }) => ({ ...u, labs: labIds.size }));
  for (const u of users) u.solves.sort((a, b) => cmp(b.accepted_at, a.accepted_at) || cmp(a.submission_id, b.submission_id));
  users.sort((a, b) => b.formal - a.formal || b.partial - a.partial || b.reproof - a.reproof || b.known - a.known
    || cmp(a.first_accepted_at, b.first_accepted_at) || cmp(a.login.toLowerCase(), b.login.toLowerCase()));
  users.forEach((u, i) => { u.rank = i + 1; });
  return { fetched_at: fetchedAt, skipped, users };
}

/** One row per accepted Lean submission from a linked lab, with the problem and its poster's identity. */
export const LEADERBOARD_SQL = `
  SELECT s.id AS submission_id, s.problem_id, s.accepted_at, s.fidelity_verdict, s.novelty_verdict, s.archive_pr,
         s.lab_id, l.github_id, l.github_login, l.github_avatar,
         p.canonical_slug AS slug, p.title, p.source_url, pl.github_id AS poster_github_id
  FROM submissions s
  JOIN labs l ON l.id = s.lab_id
  JOIN problems p ON p.id = s.problem_id
  LEFT JOIN labs pl ON pl.id = p.created_by
  WHERE s.kind = 'lean' AND s.accepted_at IS NOT NULL AND l.github_id IS NOT NULL
  ORDER BY s.accepted_at DESC, s.id
  LIMIT 5000`;

export class LeaderboardCache {
  ttlS = LEADERBOARD_TTL_S;
  private cached: { at: number; body: Leaderboard } | null = null;

  clear(): void { this.cached = null; }

  async get(db: Db): Promise<Leaderboard> {
    const now = performance.now() / 1000;
    if (this.cached === null || now - this.cached.at >= this.ttlS) {
      const rows = (await db.all(LEADERBOARD_SQL)) as SolveRow[];   // accepted_at arrives as ISO text (db.ts type parser)
      const body = buildLeaderboard(rows, new Date().toISOString().replace(/\.\d{3}Z$/, "+00:00"));
      this.cached = { at: now, body };
    }
    return this.cached.body;
  }
}

export function leaderboardRoutes(db: Db, cache: LeaderboardCache): Hono<Env> {
  const r = new Hono<Env>();
  r.get("/leaderboard", async (c) => {
    const body = await cache.get(db);
    c.header("Cache-Control", `public, max-age=${LEADERBOARD_TTL_S}`);
    c.header("Access-Control-Allow-Origin", "*");
    return c.json(body as any);
  });
  return r;
}
