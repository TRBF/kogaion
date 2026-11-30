# RESUME NOTES (written 2026-11-30 ~23:50 UTC at handoff from the laptop to the cloud machine)

Read first: ORCHESTRATOR.md (incl. §9 budget policy), ledger.jsonl (via `scripts/ledger.py status|show <slug>`), STATUS.md.

## Where the lab runs now
- From this point the hunt loop runs on a dedicated cloud machine (16 vCPU, 64 GB; all tool tiers OK: venv, cadical, kissat, drat-trim, nauty, lean, gap). The laptop that ran earlier sessions has 7 GB RAM and must not run compute agents. Only ONE orchestrator may run at a time on this ledger.
- Before dispatching anything: `git pull --ff-only origin main`. Commit after every problem-level event and push (if the push is rejected, pull --rebase and retry; never force-push).

## Scoreboard at handoff
- SOLVED_FORMAL (1): lattice-sensitivity-zd-colorings. NEEDS HUMAN EXPERT REVIEW before any announcement.
- PARTIAL (8): rectangle-free (Lean), behague r(d)=3 d<=54, kourovka-21-130 (Sun), intersecting-triangulations N=10, kardos n<=22, barat R(n)=3n-1 n<=7, hahn rc=2 n<=12, and NEW today: meunier-stable-kneser-chromatic-number (sk+2 theorem, 3/3 verifiers CORRECT, conditional on Talbot 2003 Thm 3 uniqueness; 31 SAT instances; writeup.pdf 16 pp.).

## UNVERIFIED (4) — verification is never budget-limited; do these first
1. **kourovka-20-37-hooshmand-subset-factorization** — novelty check DONE (NEW; A8 and U4(2) follow from BGV Prop. 1(ii), credit so; cite withdrawn Gasimli arXiv:2006.06396). Verifier was running on the laptop at handoff; check `problems/<slug>/verification.md` and the ledger history. If verification.md is absent or incomplete: re-dispatch the verifier (prompt in ledger history, 2026-11-30). Note results_g2/g5/g8.json (>5 MB) were deleted; the verifier must regenerate or restrict the claim. Then PARTIAL + writeup.
2. **kourovka-21-27-derangement-products** — novelty check DONE (PARTIALLY KNOWN; see ledger note: S10(2) only 10/12 maximal classes, O8+(3) not new, ClassicalMaximals bug already fixed upstream in v1.2, rerun odd-q phase-3 groups under v1.2; the VM's GAP has ClassicalMaximals 1.2 installed in tools/gap/pkg/ClassicalMaximals-1.2, the laptop still has 1.1). Verifier was running on the laptop at handoff; check verification.md. Then PARTIAL (with the corrected claim) + writeup.
3. **kamatchi-arumugam-distance-antimagic** — computation complete: order <= 10 (10,014,882 twin-free graphs, all labelled; counts = OEIS A004110) and twin-free trees <= 26. Needs: (a) a fresh `verifier` with its OWN code: regenerate geng n=8..10, recount twin-free graphs, spot-check >= 100k labellings from the gitignored certificates (regenerate via compute/report.md commands; ~15 s on 16 cores), check the tree pipeline; (b) `lit-checker` novelty mode for "distance antimagic order 10 / trees up to 26". Then PARTIAL + writeup. Optional next round (computation-only): order 11 summary statistics.
4. **horak-rosa-extended-petersen-class-1** — k = 2..9 Class 1 with certificates (compute/run2/certs); k = 10: 793/4654 orbits done. Needs: finish k = 10 and 11 (`solve.py 10 14 plain`, `verify_independent.py 10`, same for 11; k = 11 certs ~31 MB -> gzip + .gitignore + regeneration note), a fresh `verifier` (own graph builder + colouring checker over all certificates; re-prove the units/complement symmetry reduction), `lit-checker` novelty mode. Then PARTIAL + writeup.

## OPEN with work in progress
- **gyarfas-3-colour-6-chromatic-monochromatic-p3** — round paused: no counterexample n <= 10 exhaustive, SAT (CaDiCaL, no proof logs, conditional on Kostochka-Yancey) UNSAT n = 8..13. Resume per compute/report.md: decomposition test on the complete chi>=6 lists for n = 11, 12 (minutes), geng n = 13 (~2 CPU-h), SAT n = 14..16 with DRAT logging. This completes the one allowed computation round; then verifier.
- Interrupted earlier (from 2026-11-27, never resumed): kourovka-15-29 (Mann/Berkovich p-groups), kourovka-14-74 (Pyber). Check problems/<slug>/compute/ before re-dispatching; each gets one computation round.

## Other
- STALLED (5): erdos-195, rainbow-multiples-195, graham-P58, salia, luzar-sotak — revisit only on new input.
- 124 CANDIDATE problems unchecked; discovery JSON in discovery/. Queue has 18 scored OPEN problems, so no discovery round is needed yet.
- Lean: lattice-sensitivity + rectangle-free complete; behague r(d) formalizer was interrupted (partial files may be in lean/OpenProblems/OpenProblems/).
- Repo pack ~790 MB (history includes tools/gap by mistake); history rewrite is the human's call.
