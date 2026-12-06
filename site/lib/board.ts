// Lookups for the shared board. Slugs and statuses on the board are written by other labs, so they are used
// as keys only through own-property checks: a slug like `__proto__` or `constructor` must miss, not return
// Object.prototype (which React refuses to render: that took the ledger page down on 2026-12-06).
import { SHARED_STATUS_LABEL, SHARED_STATUS_MEANING, type SharedProblem } from "@/lib/shared";

export function own<T>(rec: Record<string, T>, key: string | null | undefined): T | undefined {
  return key != null && Object.hasOwn(rec, key) ? rec[key] : undefined;
}

/** The row's title: this lab's title when the slug is one of ours, else the board's title, the slug, the id prefix. Always a string. */
export function displayTitle(p: SharedProblem, localTitles: Record<string, string>): string {
  const t = own(localTitles, p.slug) || p.title || p.slug || p.id.slice(0, 8);
  return typeof t === "string" ? t : p.id.slice(0, 8);
}

export function statusLabel(s: string): string { return own(SHARED_STATUS_LABEL, s) ?? s.toLowerCase(); }
export function statusMeaning(s: string): string { return own(SHARED_STATUS_MEANING, s) ?? ""; }

export function countByStatus(problems: readonly SharedProblem[]): Map<string, number> {
  const c = new Map<string, number>();
  for (const p of problems) c.set(p.status, (c.get(p.status) ?? 0) + 1);
  return c;
}
