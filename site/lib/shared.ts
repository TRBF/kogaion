import sharedRaw from "@/data/shared.json";
import type { Problem } from "@/lib/data";

// Shape written by scripts/shared_snapshot.py (every 15 minutes, committed only when the board changed).
export type SharedClaim = { lab: string; since: string };
export type SharedAssessment = { N: number | null; T: number | null; labs: number; lit_verdict: string | null; maintainer: boolean } | null;
export type SharedAccepted = { lab: string; summary: string | null; novelty: string | null; fidelity: string | null; flags: string[] } | null;
export type SharedProblem = {
  id: string; slug: string | null; title: string | null; source_key: string | null; source_url: string | null;
  status: string; live_claims: number; claims: SharedClaim[]; assessment: SharedAssessment; accepted: SharedAccepted;
};
export type SharedSubmission = {
  id: string; problem_id: string; lab: string; kind: string; claimed_status: string; created_at: string; accepted_at: string | null;
  gates: { build: string | null; fidelity: string | null; novelty: string | null }; worker_state: string | null; archive_pr: string | null;
};
export type Shared = { fetched_at: string | null; problems: SharedProblem[]; submissions: SharedSubmission[] };

export const STALE_MS = 24 * 60 * 60 * 1000;
const raw = sharedRaw as Shared;

/**
 * "live" when the snapshot is younger than 24 hours at build time; otherwise the page uses ledger.json only.
 * The site is a static export, so this is evaluated when the site is built, not when it is viewed; the snapshot
 * Action rebuilds the site on every change, and the badge prints the fetch time so readers can judge for themselves.
 */
export function boardState(now: number = Date.now()): "live" | "stale" | "absent" {
  if (!raw.fetched_at) return "absent";
  const age = now - Date.parse(raw.fetched_at);
  return Number.isFinite(age) && age < STALE_MS ? "live" : "stale";
}

export const shared: Shared | null = boardState() === "live" ? raw : null;
export const sharedFetchedAt: string | null = raw.fetched_at;

const bySlug = new Map<string, SharedProblem>();
const byId = new Map<string, SharedProblem>();
for (const p of shared?.problems ?? []) {
  byId.set(p.id, p);
  if (p.slug) bySlug.set(p.slug, p); // canonical_slug equals the local slug for every problem this lab seeded
}

export function sharedFor(p: Problem): SharedProblem | undefined { return bySlug.get(p.slug); }
export function sharedProblemById(id: string): SharedProblem | undefined { return byId.get(id); }

/** Submissions not yet accepted (and not failed; the API already filters those out). Structured fields only. */
export function unreviewed(): SharedSubmission[] {
  return (shared?.submissions ?? []).filter((s) => !s.accepted_at);
}

export function ageDays(iso: string, now: number = Date.now()): number {
  const d = Math.floor((now - Date.parse(iso)) / 86400000);
  return Number.isFinite(d) && d >= 0 ? d : 0;
}

export const SHARED_STATUS_LABEL: Record<string, string> = {
  OPEN: "open", CLAIMED: "claimed", STALLED: "stalled", UNVERIFIED_EXTERNAL: "submitted, unreviewed",
  SOLVED_FORMAL: "solved, formal", PARTIAL: "partial", KNOWN_RESULT: "known result", ALREADY_SOLVED: "already solved",
};

export function gateText(v: string | null | undefined): string { return v ?? "pending"; }

/** Links in shared.json come from other labs: only plain http(s) URLs become links. */
export function safeUrl(u: string | null | undefined): string | null {
  return u && /^https?:\/\//i.test(u) ? u : null;
}
