# Methodology

This document explains, for a human reader, how the lab works and what its
status labels mean. The operational source of truth that the agents actually
follow is [`ORCHESTRATOR.md`](../ORCHESTRATOR.md); if the two disagree, the
orchestrator prompt wins and this file has a bug.

## Overview

A single orchestrator session (Claude Code, running `/hunt` or `/attack`) keeps
a ledger of problems and dispatches specialised subagents. It never does the
mathematics itself. Problems flow from discovery through a literature check,
scoring, parallel solving and computation, and then through a verification
gauntlet that is deliberately harder to pass than the solving stage. Every step
leaves files under `problems/<slug>/`, and every status change is an
append-only line in `ledger.jsonl`.

The design premise is that language-model proofs of open problems are wrong by
default. The pipeline is built to find the error, not to find the proof.

## Roles

**scout.** Reads assigned sources (Erdős problems site, Kourovka Notebook, AIM
and BCC problem lists, survey "open problems" sections, high-vote
MathOverflow) and returns candidate problems as JSON: verbatim statement with
every quantifier and definition, citation, prominence, last known status,
partial results. It may not paraphrase a statement. Auto-generated conjectures
are excluded unless a human expert has since studied them.

**lit-checker.** Decides whether a problem is still open as of today. Searches
arXiv, Scholar, Semantic Scholar, zbMATH and the web under the problem's names,
formulas and authors; follows forward citations; checks tracker pages and blogs;
checks recent AI-assisted claims. Logs every query. Outputs OPEN with a
confidence, SOLVED with a citation, PARTIALLY SOLVED, or AMBIGUOUS. It defaults
to suspicion.

**solver.** Attacks a problem with one assigned strategy, writes every step out
in full, and marks anything uncertain with `[GAP]`. Several solvers run in
parallel with different strategies and do not see each other's work.

**computer.** Does the experimental mathematics: small cases, counterexample
search (brute force, SAT, CP-SAT, z3, local search), pattern detection, and
numerical testing of conjectured lemmas before anyone tries to prove them. Exact
arithmetic where correctness matters. All code and outputs are saved under
`compute/` with the command used, so a reader can rerun them. It reads
`tools/manifest.json` and must say when a tool it wanted is missing.

**verifier.** An adversary. It receives only the original statement and the
final proof, is told the proof is probably wrong, and hunts for the error:
quantifiers, inequality directions, hypotheses of cited theorems, case splits,
induction steps, and every computation (which it reruns in a fresh way). It also
compares the proved statement against the original source word by word.

**formalizer.** Writes the statement and proof in Lean 4 with Mathlib. No
`sorry`, `admit`, or new axioms. Reports `#print axioms`. For computational
results it produces or checks a certificate instead.

## Pipeline

```
 sources ──> scout ──> lit-checker ──> score N×T ──> queue
                                                      │
                 ┌────────────────────────────────────┘
                 v
        computer ∥ solver ∥ solver ∥ solver ──> critic ──> no claim? ──> STALLED / OPEN
                                                  │
                                              claim
                                                  v
        6.1 statement fidelity ──> 6.2 novelty re-check ──> 6.3 three adversarial verifiers
                                                                          │
                                                                  all fail to break it
                                                                          v
                                                     6.4 formalizer (Lean / DRAT / reimplementation)
                                                                          v
                                                      ledger status + STATUS.md + writeup.tex
```

## Status labels

| label | meaning | minimum evidence |
|---|---|---|
| `CANDIDATE` | found by a scout, not yet lit-checked | scout record |
| `OPEN` | lit-check says open; scored and queued | `lit_check.md` |
| `IN_PROGRESS` | a solving round is running | attempts in progress |
| `UNVERIFIED` | something is claimed but has not passed §6 | attempt files |
| `PARTIAL` | a verified result that is weaker than the full statement (special case, bound, finite range) | 6.1 through 6.3, plus 6.4 where feasible |
| `SOLVED_INFORMAL` | full statement proved; three verifiers found no gap; no formal proof | 6.1 through 6.3. Flagged "needs expert review" |
| `SOLVED_FORMAL` | full statement proved and kernel-checked in Lean, or certified | 6.1 through 6.4 |
| `STALLED` | budget exhausted without progress; partials recorded | failure reasons written down |
| `KNOWN_RESULT` | our proof is correct but the result or method was already in the literature | citation |
| `ALREADY_SOLVED` | the problem was solved before we started | citation in `lit_check.md` |
| `REJECTED` | a claimed proof was broken by a verifier; error report kept | `verification.md` |
| `AMBIGUOUS` | the statement cannot be pinned down precisely | note |
| `SKIPPED` | out of scope (ill-posed, auto-generated, too obscure) | note |

A status is never higher than its evidence. When unsure, it is `UNVERIFIED`.

## Verification levels

**6.1 Statement fidelity.** A fresh verifier compares the theorem actually
proved against the original source, word by word. This catches the most common
failure: proving a special case, a weaker variant, a "sufficiently large n"
version of an "all n" claim, or a different normalisation. A mismatch
downgrades the result to PARTIAL or rejects it.

**6.2 Novelty re-check.** A fresh lit-checker searches for the method and the
key lemmas, not just the problem's name. If the argument is already in print or
is an easy corollary of a known result, the status is KNOWN_RESULT.

**6.3 Independent adversarial review.** At least three verifiers, none of whom
saw the solving process, receive only the statement and the final proof with
the instruction that it is probably wrong. All three must fail to find a real
gap. Any substantive objection sends the problem back to solving.

**6.4 Formal verification.** Preferred whenever feasible. A Lean 4 proof whose
`#print axioms` lists only `propext`, `Classical.choice` and `Quot.sound`; or,
for computational results, a DRAT proof accepted by `drat-trim`, a Lean
`decide` certificate, or an independent reimplementation in a different
language or approach that agrees on every value. A separate verifier confirms
that the Lean statement encodes the original problem faithfully.

## Budget and stall policy

Each problem gets at most two solving rounds (a round is one computer, up to
three solvers, and one critic), roughly 1.5M subagent tokens, unless a round
produced a verified new lemma that changes the attack. A third round needs the
critic to name a specific unexploited lever. If two independent solvers hit the
same obstruction, or the critic sees no promising direction, the problem is
marked STALLED with its partials recorded. Verification is never
budget-limited. A STALLED problem is revisited only on new external input (a
new paper, a new tool) or a concrete new idea, never by rerunning the same
strategies. Counterexample hunts and small-case extensions get one round; the
range reached is recorded and the problem is left.

## Problem directory contract

| file | contents |
|---|---|
| `statement.md` | verbatim statement, source citation, scout notes, initial N and T |
| `lit_check.md` | the literature search log and verdict |
| `attempts/` | one file per solver attempt, with `[GAP]` markers |
| `compute/` | all code and outputs; `compute/report.md` records what was computed, how, and how to rerun it |
| `lemmas.md` | reusable verified lemmas, if any |
| `verification.md` | every verifier report, including the ones that found errors |
| `lean/` | Lean sources (also registered as a module under `lean/OpenProblems/OpenProblems/`) |
| `writeup.tex` | the final write-up, present only when status is PARTIAL or higher |

Compute artifacts over 5 MB are not committed; `compute/report.md` says how to
regenerate them.

## What "formal" means here

Formal means one of: a Lean 4 theorem that compiles against Mathlib with zero
`sorry` and only the three standard axioms; a DRAT proof of unsatisfiability
accepted by `drat-trim` for an encoding whose clauses a verifier has checked
against the definition; or a computation reproduced by an independent
implementation written without sight of the first. Anything else, including a
proof three verifiers failed to break, is informal and is labelled so.

## Known failure modes

- **Statement drift.** The proof is of a neighbouring statement. Caught by 6.1.
- **Already known.** Open-problem lists go stale; many "open" problems were
  settled years ago. Caught by the lit-check and again by 6.2.
- **Confident invalid steps.** "Clearly", "it is easy to see", a cited theorem
  whose hypotheses do not hold. Caught by 6.3.
- **Silent scope reduction in computation.** A sweep that quietly stops at a
  smaller bound than reported. Caught by independent reimplementation and by
  requiring exact ranges in `compute/report.md`.
- **Optimistic labelling.** Mitigated by the rule that a status can only be as
  strong as its evidence and that failures are never deleted from the ledger.

## Reproducing a result

1. Clone the repo and run `./setup.sh` (add `--lean` to check Lean proofs,
   `--gap` for the group-theory computations).
2. Open `problems/<slug>/compute/report.md` and run the recorded command with
   `.venv/bin/python`.
3. Read `problems/<slug>/verification.md` for what the verifiers checked, and
   `lean/OpenProblems/` for the formal statements; `lake build` there
   re-checks every Lean proof.

Operational source of truth: [`ORCHESTRATOR.md`](../ORCHESTRATOR.md).
