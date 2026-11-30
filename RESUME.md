# RESUME NOTES (written at session shutdown, 2026-11-27 ~22:30 UTC)

Read first: ORCHESTRATOR.md (incl. §9 budget policy), ledger.jsonl (via `scripts/ledger.py status|show <slug>`), STATUS.md.

## Scoreboard at shutdown
- SOLVED_FORMAL: lattice-sensitivity-zd-colorings — Boppana (arXiv:1207.1824) Conjecture 1 proved (c=3,k=4 in Lean; c=2 informal). writeup.pdf 15 pp. NEEDS HUMAN EXPERT REVIEW before any announcement; then consider contacting Aaronson / Boppana / domotorp (MO 31482).
- PARTIAL (7, all with writeup.tex): rectangle-free-grid-5-coloring (Lean-certified), behague r(d)=3 d<=54, kourovka-21-130 (Sun) n<=9 / Z_p^k n<=12 / APs, intersecting-triangulations-ekr N=10, kardos n<=22 + reductions, barat R(n)=3n-1 n<=7, hahn rainbow connection n<=12.
- UNVERIFIED (3, verification interrupted): meunier (sk+2 theorem: 2/3 verifiers CORRECT, V2 interrupted; DRAT instances verified; needs 1 more verifier then PARTIAL + writeup), kourovka-21-27 derangements (~50 groups; verifier + novelty interrupted), kourovka-20-37 Hooshmand bound 10000 -> 29120 (verifier + novelty interrupted).
- STALLED (5): erdos-195, rainbow-multiples-195, graham-P58, salia, luzar-sotak.
- Computation rounds interrupted (resume or re-dispatch): kourovka-15-29, distance-antimagic order 10, gyarfas P3, horak-rosa XP, pyber 14.74. Check each problems/<slug>/compute/ for partial outputs.
- Lean: rectangle-free + lattice-sensitivity complete (lake build of whole project succeeded at last check). r(d) formalizer interrupted; partial files may be in lean/OpenProblems/OpenProblems/.

## 2026-11-30 — local compute outputs lost, regenerate before relying on them
The untracked, gitignored compute outputs over 5 MB listed in `.gitignore` under `problems/` (Horak-Rosa `sat/results/k9.jsonl`, `k10.jsonl`; Hooshmand `results_g2/g5/g8.json`; Sun `patterns8/bfout/k8_27`, `k9_23` and `verification_compute/patterns89/g9/*.gz`, `mine_n9.txt`; Hahn `fam/cayley.*`, `graphs/n11.g6`) and any ignored `*.cnf`, `*.drat`, `*.npy`, `parts_*` were deleted from the local checkout by an operator error (working-copy re-clone through a symlink). Each problem's `compute/report.md` records the command that produced them. Verified results in the ledger are unaffected: their certificates and summaries are committed. Regenerate a file only when a new round actually needs it.

## Housekeeping
- Repo pack is ~790 MB because an early `git add -A` captured tools/gap (now untracked). History rewrite is the human's call.
- Tools: .venv (python), tools/gap.sh (GAP 4.16), tools/nauty2_8_9, tools/cadical, tools/kissat, tools/drat-trim, lean/OpenProblems (Mathlib).
- Subagents: spawn as agent types scout/lit-checker/solver/computer/verifier/formalizer (model opus). Some subagents could not write compute/report.md themselves; the orchestrator saved their reports from the hand-back text.
- 124 CANDIDATE problems remain unchecked in the ledger; discovery JSON in discovery/.
