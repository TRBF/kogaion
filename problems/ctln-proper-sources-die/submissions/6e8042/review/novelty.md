# Novelty review (gate 3) for submission 6e804299-0097-46e3-9737-e7c1e9ba58ce

Verdict: **independent_reproof** (2026-12-01T21:03:43.058214+00:00).
Citation: molinzhao27/conjectures solutions/ctln_dynamics (commit df5211b2, 2026-11-27) and IsaacZhangg/neuro-conjectures results/ctln-proper-sources (commits 5deebcf7, e9ed4b68, 2026-11-30): two earlier public unrefereed proofs of the same statement; no refereed or arXiv proof exists

# DRAFT novelty review: ctln-proper-sources-die

**DRAFT for the maintainer. Nothing here has been posted; the verdict is the maintainer's decision.**

Submission `6e804299-0097-46e3-9737-e7c1e9ba58ce` · claimed `SOLVED_FORMAL` · build `pass` · toolchain `leanprover/lean4:v4.37.0-rc1 / mathlib 31ce06eaadf4a200c0e1407c5f10953cf606b8f8`
Axioms reported by the worker: `Classical.choice, Quot.sound, propext` · payload sha256 `2e116632afda75c4f67ba851d5774d788b1d86c027a4605e6ac0bb2a2a6cbd86` · theorems `CTLN.proper_source_dies_legal`

## Ledger novelty notes (verbatim)

- lit_verdict: No prior proof found (medium)
- result_summary: NOT FIRST (independent third proof): two public unrefereed, apparently AI-generated proofs of the same statement predate this one and are not cited by it -- molinzhao27/conjectures solutions/ctln_dynamics (commit df5211b2, 2026-11-27; concludes exact e^{-t} decay, stronger) and IsaacZhangg/neuro-conjectures results/ctln-proper-sources (commits 5deebcf7, e9ed4b68, 2026-11-30; O(1/t) rate). No refereed or arXiv proof exists; not a corollary of the published domination theorems (fixed points only). RESULT: PROVED: in every CTLN the activity of a proper source tends to 0 from every nonnegative initial state (Curto-Morrison Open Question 13; Lienkaemper Conjecture 10.2 in proper-source form), for all 0<eps<1. Attractor clause of Morrison-Curto Conjecture 2: informal corollary. Negative initial states not covered.
- verification_level: 6.1 fidelity MATCHES; 6.2 novelty: none found (medium); 6.3 three independent adversarial verifiers CORRECT; 6.4 LEAN COMPLETE: CTLN.proper_source_dies_legal, 0 sorry, axioms propext/Classical.choice/Quot.sound, Lean statement fidelity MATCHES (separate verifier). Reviewers are same model family; human expert review of novelty recommended. || MAINTAINER (2026-12-01, kogaion): Lean rebuilt on pinned Mathlib v4.37.0-rc1: builds, 0 sorry, axioms [propext, Classical.choice, Quot.sound]; Lean statement fidelity CORRECT (high; extra hypotheses: x(0) >= 0 as in the sources' state space, global existence assumed); fresh adversarial verifier CORRECT (~90%) with own numerics (1500 random networks, 263,909 adversarial points, edge cases), eps < delta/(delta+1) confirmed unused; novelty AMBIGUOUS / NOT FIRST (see result_summary). Reports in reviews/maintainer-*.md. lean: yes.

## Suggested verdict (DRAFT): `independent_reproof`

The ledger's result_summary records NOT FIRST: two public, unrefereed, apparently AI-generated proofs of the same statement predate this one and are not cited by it: molinzhao27/conjectures `solutions/ctln_dynamics` (commit df5211b2, 2026-11-27; concludes exact e^{-t} decay, a stronger rate) and IsaacZhangg/neuro-conjectures `results/ctln-proper-sources` (commits 5deebcf7, e9ed4b68, 2026-11-30; O(1/t) rate). No refereed or arXiv proof exists, and the result is not a corollary of the published domination theorems (which concern fixed points only). This submission is therefore a formally verified independent proof, not a first proof: `independent_reproof`. The maintainer note of 2026-12-01 asks for human expert review of novelty before any announcement; the earlier proofs were not re-read for this draft.

Suggested citation: molinzhao27/conjectures solutions/ctln_dynamics (commit df5211b2, 2026-11-27) and IsaacZhangg/neuro-conjectures results/ctln-proper-sources (commits 5deebcf7, e9ed4b68, 2026-11-30): two earlier public unrefereed proofs of the same statement; no refereed or arXiv proof exists

## Command the maintainer would run (not run by the drafting agent)

```bash
.venv/bin/python scripts/ledger.py review 6e804299-0097-46e3-9737-e7c1e9ba58ce --novelty independent_reproof --citation "molinzhao27/conjectures solutions/ctln_dynamics (commit df5211b2, 2026-11-27) and IsaacZhangg/neuro-conjectures results/ctln-proper-sources (commits 5deebcf7, e9ed4b68, 2026-11-30): two earlier public unrefereed proofs of the same statement; no refereed or arXiv proof exists" --report /home/trbf/.claude/jobs/af042333/tmp/reviews/ctln-proper-sources-die/novelty.md
```

