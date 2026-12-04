import raw from "@/data/ledger.json";
import installsRaw from "@/data/installs.json";
import type { Journey } from "@/lib/sigil";

export type HistoryEntry = { t: string | null; note: string };
export type Problem = {
  slug: string;
  status: string;
  title: string;
  N: number | null;
  T: number | null;
  source_short: string;
  source: string;
  statement: string;
  partial_results: string;
  lit_verdict: string;
  claimed_result: string;
  result_summary: string;
  verification_level: string;
  blocked_on_human: string;
  writeup_pdf?: boolean;
  updated: string | null;
  history: HistoryEntry[];
  journey?: Journey;
};
export type Ledger = { generated: string; counts: Record<string, number>; order: string[]; problems: Problem[] };

export const ledger = raw as Ledger;

export type Installs = {
  updated: string;
  since: string;
  latest: { date: string; clones: number; unique_clones: number; views: number; unique_views: number };
  totals: { clones: number; views: number };
};
export const installs = installsRaw as Installs;
export const ORDER = ledger.order;
export const REPO = "https://github.com/TRBF/kogaion";

export const RESULT_STATUSES = ["SOLVED_FORMAL", "SOLVED_INFORMAL", "PARTIAL"];

export const STATUS_LABEL: Record<string, string> = {
  SOLVED_FORMAL: "solved, formal",
  SOLVED_INFORMAL: "solved, informal",
  PARTIAL: "partial",
  UNVERIFIED: "unverified",
  IN_PROGRESS: "in progress",
  OPEN: "open",
  CANDIDATE: "candidate",
  STALLED: "stalled",
  REJECTED: "rejected",
  KNOWN_RESULT: "known result",
  ALREADY_SOLVED: "already solved",
  AMBIGUOUS: "ambiguous",
  SKIPPED: "skipped",
  POLICY: "policy",
};

export const STATUS_MEANING: Record<string, string> = {
  SOLVED_FORMAL: "Full statement proved and kernel-checked in Lean 4, or certified.",
  SOLVED_INFORMAL: "Full statement proved; three adversarial verifiers found no gap; no formal proof yet. Needs expert review.",
  PARTIAL: "A verified result weaker than the full statement: a finite range, special case, or bound.",
  UNVERIFIED: "Something is claimed and has not yet passed verification.",
  IN_PROGRESS: "A solving round is running.",
  OPEN: "Literature check says open; scored and queued.",
  CANDIDATE: "Found by a scout, not yet literature-checked.",
  STALLED: "Budget exhausted without progress; partial results recorded.",
  REJECTED: "A claimed proof was broken by a verifier; the error report is kept.",
  KNOWN_RESULT: "Our proof is correct but the result or method was already in the literature.",
  ALREADY_SOLVED: "The problem was solved before we started.",
  AMBIGUOUS: "The statement cannot be pinned down precisely.",
  SKIPPED: "Out of scope: ill-posed, auto-generated, or too obscure.",
  POLICY: "Set aside by policy.",
};

export function results(): Problem[] {
  return ledger.problems.filter((p) => RESULT_STATUSES.includes(p.status));
}

export function queue(limit = 12): Problem[] {
  return ledger.problems
    .filter((p) => ["OPEN", "IN_PROGRESS", "UNVERIFIED"].includes(p.status))
    .map((p) => ({ p, prio: (p.N ?? 0) * (p.T ?? 0) }))
    .sort((a, b) => b.prio - a.prio)
    .slice(0, limit)
    .map((x) => x.p);
}

export function bySlug(slug: string): Problem | undefined {
  return ledger.problems.find((p) => p.slug === slug);
}

export function firstSentence(s: string, max = 240): string {
  const t = s.split(". ")[0].replace(/\.$/, "");
  return t.length > max ? t.slice(0, max - 1) + "…" : t;
}

export function shortVerification(v: string): string {
  if (!v) return "none";
  if (v.includes("LEAN COMPLETE")) return "Lean 4, 0 sorry";
  if (v.includes("FORMAL (certificates)")) return "Lean 4 certificates";
  if (v.includes("DRAT")) return "DRAT certificates + independent verifiers";
  if (v.toLowerCase().includes("independent")) return "independent verifiers";
  return v.split(";")[0].slice(0, 60);
}

// Readable titles for the results. Everything else falls back to the ledger title or slug.
const TITLES: Record<string, string> = {
  "lattice-sensitivity-zd-colorings": "Sensitivity of lattice colourings (Aaronson–Boppana conjecture)",
  "barat-non-nested-matching-ordered-ramsey": "Ordered Ramsey numbers of non-nested matchings (Barát–Gyárfás–Tóth)",
  "behague-hypercube-connected-1-factorization-r-d": "Connected unions of perfect matchings in the hypercube (Behague's r(d))",
  "hahn-rainbow-connection-dirac-rc2": "Rainbow connection number 2 under Dirac's condition (Hahn)",
  "intersecting-triangulations-ekr": "Intersecting families of triangulations (Kalai–Meagher)",
  "kardos-strong-6-edge-colouring-truncated-cubic": "Strong 6-edge-colouring of truncated cubic graphs (Kardoš)",
  "kourovka-21-130-sun-distinct-cyclic-sums": "Distinct cyclic sums in abelian groups (Sun, Kourovka 21.130)",
  "rectangle-free-grid-5-coloring": "Rectangle-free 5-colourings of grids (OBS₅)",
};

// One plain sentence per result, for people who are not mathematicians.
export const BLURBS: Record<string, string> = {
  "lattice-sensitivity-zd-colorings": "Proved a 2012 conjecture about colouring the points of a grid in any number of dimensions. The proof is checked by a computer, line by line.",
  "barat-non-nested-matching-ordered-ramsey": "Computed four numbers from Ramsey theory that nobody had published before, each with a certificate a program can check.",
  "behague-hypercube-connected-1-factorization-r-d": "Settled a question about the hypercube for every dimension up to 54. It was known for three dimensions before.",
  "hahn-rainbow-connection-dirac-rc2": "Checked a colouring question on every dense graph with up to 12 vertices, and found the first exceptions just below the threshold.",
  "intersecting-triangulations-ekr": "Confirmed the Kalai–Meagher conjecture for the 10-sided polygon. Previously known up to 9.",
  "kardos-strong-6-edge-colouring-truncated-cubic": "Checked a colouring question on all 7.9 million cubic graphs with up to 22 vertices. Previously known up to 4.",
  "kourovka-21-130-sun-distinct-cyclic-sums": "Proved Sun's conjecture about sums in finite groups for every set of up to 9 elements.",
  "rectangle-free-grid-5-coloring": "Found 5-colourings with no same-coloured rectangle for four grid sizes that were open. Each one is checked by a proof assistant.",
};

export function humanTitle(p: Problem): string {
  if (TITLES[p.slug]) return TITLES[p.slug];
  if (p.title && p.title !== p.slug) return p.title;
  return p.slug.replace(/-/g, " ");
}

export function fmtDate(t: string | null | undefined): string {
  if (!t) return "";
  return t.slice(0, 10);
}
