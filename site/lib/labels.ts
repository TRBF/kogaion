// Status labels, meanings and date formatting, with no ledger import, so client components
// (Orrery, Sigil, Board) can use them without bundling site/data/ledger.json.

export type HistoryEntry = { t: string | null; note: string };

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

export function fmtDate(t: string | null | undefined): string {
  if (!t) return "";
  return t.slice(0, 10);
}
