# Literature check: cfg-heilbronn-square-n10 (checked 2026-11-27)

VERDICT: AMBIGUOUS (an exact computer-assisted proof of H10 has been publicly CLAIMED, unrefereed, 2026-11-15..21; status in the literature and on the record site is still "numerically optimal only". For our purposes treat as effectively claimed: NOT a good target.)

CITATION(S):
- N. Sudermann-Merx, "From Global Optimization to Exact Coordinates: Heilbronn's Triangle Problem on the Unit Square Using Mixed-Integer Nonlinear Optimization", arXiv:2603.11107 (v1 2026-03-11, v2 2026-05-20, v3 2026-10-27; submitted to Math. Programming Computation). Code: github.com/spiralulam/heilbronn.
  - v1 title "From Computational Certification to Exact Coordinates ... Mixed-Integer Optimization" CLAIMED "the first proof" that Comellas-Yebra n=9 is optimal (15 min on a desktop). v2 softened to "epsilon-globally optimal". v3 ("revised status of results") explicitly WITHDRAWS the proof claim: optimality "within solver tolerances" for n=9 AND n=10; "proofs of optimality ... available in the literature for n<=8 but not for n=9 and n=10".
  - NO Lean / formal verification anywhere in any version (grepped v1, v2, v3 full text). The scout's "Lean-verified H_9 (Sudermann-Merx 2026)" conflates this paper with a separate project (below).
- vltanh/lean4-heilbronn (GitHub, created 2026-11-15; AI-written: ChatGPT 6 Pro draft, Claude Opus 5.5 Lean code): full Lean 4/mathlib proof, kernel-checked (no native_decide; ~434,000 certificate terms, polynomial positivity certificates found by LP), that H9 = (9*sqrt65 - 55)/320 with uniqueness of Comellas-Yebra config up to square symmetry. Registered with Palomar (PALOMAR-2026-11-20-000006 per issue #4). This is the "Lean check" for n=9.
- T. S. Orden, "Exact optimality certificates for Heilbronn's triangle problem with nine points in the unit square", Zenodo doi:10.5281/zenodo.24094373 (2026-11-10; Claude-assisted; under review): independent exact branch-and-bound, 136,050,290 leaves with exact-integer certificates, three independent checkers. Not formally verified.
- **n=10 CLAIM**: vltanh/lean4-heilbronn draft PR #2 "Heilbronn n=10: exact computer-assisted proof and hand-proof conversion" (opened 2026-11-15, last update 2026-11-21, branch proof/n10-global-exact-cover, head 60695bb, NOT merged, draft). Files n10/PROOF.md, n10/STATUS.md, n10/audit/COMPLETION_AUDIT.md claim:
  H10 = A = 0.04653741958254177..., A the real root of 3456A^3 - 1764A^2 + 268A - 9 = 0, unique maximizer = Comellas-Yebra config.
  Method: normalization (min-area enclosing parallelogram, shears) into 5 families (N, C1, C2, II, III); 22x22 cell grid, exhaustive enumeration of 888,824 anchor patterns and 49,008,609 continuous root boxes (2.6e9 enumeration nodes), interval/affine relaxation with exact integer Farkas certificates, 27 hard roots closed by replayed LP proof trees, plus a strict local-optimality theorem (sup-distance 1/2000); two independent C++ implementations agree on every pattern; Python/SymPy acceptance checker replays certificates (does not recompute enumeration). Self-described: "exact computer-assisted proof. It is not a Lean-kernel verification". Lean translation is CONDITIONAL: 22 occupancy cases (9 one-corner, 13 six-contact) still hypotheses. A "hand proof" is claimed complete in the PR text but the PR checklist still shows unchecked C1/N6 items (internal inconsistency).
- Monji, Modir, Kocuk, "Solving the Heilbronn Triangle Problem using Global Optimization Methods", arXiv:2512.14505 (Dec 2025): n=9 within solver tolerances (~23 h precomputation + 633 s); n=10 lower bound 0.0465383 (computed area 0.0465369) under two unproven structural assumptions, no upper bound within a day.
- Comellas & Yebra (2002), "New lower bounds for Heilbronn numbers", EJC 9: best-known n=10 configuration.

WHAT REMAINS OPEN (if partial):
- No peer-reviewed or formally (Lean) verified proof of H10. The only rigorous upper-bound claim is the unrefereed, AI-generated vltanh computer-assisted proof (days old). Lean formalization of n=10 is in progress by the same group with 22 cases left. Realistic remaining contribution: independent verification / completing the Lean proof - i.e. a race against an active group.
- n=11 (H11 = 1/27 Goldberg conjectured; vltanh PR #3 claims exact lower bound and reports a lost "complete" upper-bound package - unverified) and the unit-triangle versions are adjacent.

BEST KNOWN BOUNDS/PARTIAL RESULTS (n=10, unit square):
- Lower bound (rigorous, exact): Delta10 >= A = 5g^2/8 - g^3/2 = 0.0465374195825..., g = 0.3156111376... the real root of 12g^3 - 27g^2 + 20g - 4 = 0,
  g = 3/4 - (63+8*sqrt62)^(1/3)/12 - 1/(12*(63+8*sqrt62)^(1/3)). With a = 1-3g+2g^2 = 0.2523873675:
  (0,a) (a,0) (1,1-a) (1-a,1) (0,1-g/2) (g/2,1) (g,g) (1-g,1-g) (1-g/2,0) (1,g/2)
  = (0,0.2523873675) (0.2523873675,0) (1,0.7476126325) (0.7476126325,1) (0,0.8421944312) (0.1578055688,1) (0.3156111376,0.3156111376) (0.6843888624,0.6843888624) (0.8421944312,0) (1,0.1578055688).
  I re-verified numerically: min area 0.046537419583, attained by exactly 16 of 120 triangles, next smallest 0.0478065725. Matches 3456A^3-1764A^2+268A-9=0.
- Upper bound, numerical (Gurobi 13.0.3, rel. gap 1e-4, NOT rigorous): Delta10 <= 0.0465430 (Sudermann-Merx v3, type I run: 18,039 s / 446M nodes; types II/III dual bounds 0.0418335 / 0.0418329; total 6.6 h on a 15-core Apple M5 Pro laptop; also depends on the numerical n=9 cap z <= 0.0548818). Relative width 1.2e-4.
- Upper bound, claimed rigorous (unrefereed): Delta10 = A exactly (vltanh PR #2).
- Trivial rigorous: Delta10 <= Delta9 = (9sqrt65-55)/320 = 0.0548760 (now Lean-proved).

n=9 computation weight: Sudermann-Merx MINLP median 497 s (393-753 s over 5 seeds, 18.3M B&B nodes) on a laptop, but only numerical; Orden's exact proof used 136M certified leaves; vltanh Lean proof ~434k kernel-checked certificate terms. Earlier: Chen-Xu-Zeng 125 days CPU/GPU wall clock for an interval enclosure; Monji et al ~23 h.

QUERIES RUN (all 2026-11-27):
- WebFetch arxiv.org/abs/2603.11107 (abstract, history v1-v3); curl arxiv.org/html/2603.11107v3, v2, v1 + full-text grep for Lean/formal/certif/n=10/dual bound/Table 2/Table 13.
- WebSearch: "Heilbronn triangle problem unit square n=10 optimal 2026"
- WebSearch: "Heilbronn problem Lean formal verification optimal configuration square"
- WebSearch: "Monji Modir Kocuk Heilbronn triangle problem mixed-integer nonlinear arXiv"
- WebSearch: "\"Heilbronn\" ten points unit square proof H10 2026"
- WebSearch: "arXiv 2026 Heilbronn unit square ten points optimality certificate exact" (FAILED: session web-search budget exhausted)
- arXiv API: search_query=all:heilbronn sorted by date (25 most recent; nothing on square n=10 besides 2603.11107; latest 2611.33233 is a different polygon problem).
- gh api: vltanh/lean4-heilbronn repo, README, commits, issues/PRs (#2,#3,#4), n10/PROOF.md, STATUS.md, LEAN.md, audit/COMPLETION_AUDIT.md at 60695bb.
- gh api: tejstead/heilbronn-site issues (filtered square/10/proof).
- WebFetch: math.tejstead.com/heilbronn/, /heilbronn/square/; github tejstead issue #170; zenodo 10.5281/zenodo.24094373; arxiv 2609.25035.
- curl erich-friedman.github.io/packing/ (Heilbronn pages).

SOURCES CHECKED:
- arXiv:2603.11107 v1/v2/v3 - n=9,10 numerically optimal only (v1 proof claim withdrawn); no Lean; n=10 exact coords Table 13; UB 0.0465430 numerical.
- github.com/spiralulam/heilbronn - code/data for above (not inspected in detail).
- github.com/vltanh/lean4-heilbronn (main) - Lean-proved H9 + uniqueness, Nov 2026.
- vltanh/lean4-heilbronn PR #2 (draft, unmerged) - claimed exact computer-assisted proof of H10; Lean conditional on 22 cases.
- vltanh/lean4-heilbronn PR #3 - n=11 only lower bound 1/27 verified; upper bound package "missing".
- vltanh/lean4-heilbronn issue #4 -> Zenodo 10.5281/zenodo.24094373 (Orden) - exact H9 proof, Nov 10 2026, no n=10.
- arXiv:2512.14505 (Monji-Modir-Kocuk) - n=9 numerical; n=10 LB under assumptions, no UB.
- math.tejstead.com/heilbronn/square/ (successor of Friedman's Packing Center; record keeper) - n=9 and n=10 marked "numerically optimal" (Sudermann-Merx); n=8 last "proven"; n=11 record Goldberg 1972 (=1/27). Site has not (yet) registered the Orden/vltanh proofs.
- erich-friedman.github.io/packing/ - Heilbronn pages now redirect to math.tejstead.com; old pages 404.
- tejstead/heilbronn-site issues #170/#190 - triangle (not square) n=10 claimed proven by NERD-NEH007 (Claude-assisted, Zenodo), Nov 22-23 2026. Irrelevant region but shows the same AI-assisted wave.
- arXiv:2609.25035 (Trela, KKT stresses) - structural theory, no n=10 claim.
- arXiv:2607.15021 - unit triangle n<=8 certificates; not the square.
- Not accessed directly: Comellas-Yebra 2002 EJC, Cantrell's pages, Zeng-Chen 2011, Dehbi-Zeng 2022 (cited secondhand via 2603.11107 and Tej Stead site; no n=10 proof claimed in any of them). Google Scholar / Semantic Scholar forward-citation traces not run (web search budget exhausted); arXiv listing and GitHub ecosystem checked instead.

NOTES:
- Scout errors: (1) n=9 was NOT settled "by mixed-integer optimization with a Lean check" in one paper. Sudermann-Merx's MINLP is numerical-only (proof claim withdrawn in v3); the rigorous n=9 proofs are Orden (Zenodo, exact B&B, Nov 10) and vltanh (Lean 4, Nov 15-20), both AI-assisted, unrefereed. (2) "15 min" is v1's figure; v3 says ~8 min median. (3) n=11 best known is Goldberg's 1/27 (1972), per Tej Stead and vltanh, not AlphaEvolve.
- The n=10 race is live and moving daily: same group (vltanh) has an exact claim and is formalizing in Lean; Sudermann-Merx estimates n=11 at ~a week of laptop MINLP. Any attempt here would at best duplicate/verify. Recommend demoting T and N for this slug; if anything, an independent verification of PR #2's certificate package or the n=11 upper bound are the residual openings, both contested.
