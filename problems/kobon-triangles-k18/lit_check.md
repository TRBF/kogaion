# Literature check: Kobon triangles, k = 18 (checked 2026-11-27)

VERDICT: OPEN (confidence high) for general arrangements (multiple points allowed), BUT the statement is mis-framed.
"93 vs 94" is NOT a published, refereed gap. The precise status:
  * SIMPLE arrangements (no 3 lines through a point): KNOWN_RESULT. N_simple(18) = 93, because Blanc's bound
    floor(n(n-5/2)/3) = 93 (Blanc, arXiv:0801.2845, Geombinatorics 21 (2011)) is attained by Bader's arrangement.
  * ARBITRARY arrangements (the real Kobon problem; even-n records use triple points): the refereed/arXiv literature
    gives 93 <= N(18) <= 96 (Tamura). Clement-Bader's 95 is an unpublished draft whose proof has a gap.
    The "94" in Wikipedia/OEIS comes from the Bartholdi-Blanc-Loisel bound floor(n(n-7/3)/3), which holds only for
    SIMPLE arrangements (BBL arXiv:0706.0723, Thm 1.1; the paper is restricted to simple arrangements). It is copied
    into the tables by mistake.
  * Unrefereed, AI-assisted (Claude Opus 5.5 + GPT 6.1), computer-certified claim (Srirangam, GitHub, Sep-Oct 2026):
    N(18) <= 94 for all arrangements and pseudoline arrangements, and <= 93 when no point lies on 4 or more lines.
    A 94 would need an "all-8" fourfold point. Proving K(18) = 93 is explicitly left OPEN there.
  * Parpalak-Utkin (arXiv:2611.03096, 2 Nov 2026) conjecture N(n) <= floor(n(n-2)/3) - floor(n/6) for even n.
    At n = 18 this gives 93, so a 94 would disprove their conjecture.

CITATION(S):
- J. Blanc, "The best polynomial bounds for the number of triangles in a simple arrangement of n pseudo-lines",
  arXiv:0801.2845; Geombinatorics 21 (2011) 5-17. Simple affine even n: a3 <= floor(n(n-5/2)/3) (n = 0,4 mod 6),
  (n(n-5/2)-2)/3 (n = 2 mod 6).
- N. Bartholdi, J. Blanc, S. Loisel, arXiv:0706.0723 (Contemp. Math. 453, 2008). Thm 1.1: as3(n) <= floor(n(n-7/3)/3)
  for even n. "as3" is the maximum over SIMPLE arrangements. This is the source of the "94".
- G. Clement, J. Bader, "Tighter upper bound for the number of Kobon triangles", 2007 draft (oeis.org/A006066/a006066.pdf).
  Claims floor(n(n-2)/3) - 1 for n = 0,2 mod 6, i.e. 95 at n = 18. Lemma 1 Step 3 is false: Parpalak-Utkin give a
  counterexample (6 lines = triangle + medians), recorded by Savchuk in an OEIS comment dated 2026-10-09.
  MathWorld (updated 2026-11-25) says: "Their proof has a gap."
- R. Parpalak, D. Utkin, "Non-simple arrangements of lines and pseudolines with many triangles",
  arXiv:2611.03096 (2026-11-02). Exhaustive search for non-simple pseudoline arrangements. Exact values:
  n = 6, 8, 10, 12, 14 give 7, 15, 25, 38, 54, and K(11) = 32 holds for all multiplicities (Thm 3.12).
  Sec. 5.2: "For non-simple arrangements the only applicable upper bound is (1.2) [Tamura]." Conjecture 5.1 as above.
  An infinite series 6*2^t+2 exceeds Blanc's simple bound by one.
- R. Parpalak, D. Utkin, arXiv:2607.29236 (enumeration, odd n) and arXiv:2604.22035 (the 18*2^t+1 series).
- P. Savchuk, arXiv:2507.07951 (v2, 3 Oct 2026). Table encoding, Kissat SAT, heuristic straightening. Shows that no
  SIMPLE PERFECT arrangement of 11 pseudolines has 33 triangles.
- Papex Labs (Claude Opus 5.5), github.com/papexlabs/kobon-triangles (v1 Oct 2026, v2 2026-11-10, on Zenodo).
  Independent SAT proof that 11 pseudolines of any multiplicity give at most 32 triangles: CaDiCaL plus LRAT checking,
  with a cube-and-conquer of 67,614 leaves.
- R. H. Srirangam (AI-assisted), github.com/srirangam-r/kobon_triangles (last commit 2026-10-30), paper/kobon18.pdf.
  Main claims (none human-refereed):
  - T <= 94 for every 18-line or pseudoline arrangement. Method: per-line LP rational certificates checked by an exact
    DP over a finite "line automaton", with SAT/DRAT local facts.
  - T <= 93 when multiplicity <= 3.
  - A 94 must have an all-8 fourfold point.
  - The BBL bound holds for multiplicity <= 3 for all even n from 6 to 40.
  - K(14) = 54 and K(10) = 25 for all arrangements.
  - Catalogue of 14,376 distinct 93-triangle 18-line arrangements.
  Post-deadline status: "Stage 2 closed"; H = 0 and H = 1 are excluded; H = 2 is partial; H >= 3 is open.
  The repo explicitly says "K(18) = 93 ... open". It also says an exhaustive pruned search over 18 lines "is not feasible".

WHAT REMAINS OPEN:
- General N(18): rigorously (arXiv/refereed) 93 <= N(18) <= 96. Taking the Srirangam certificates as correct (they are
  unrefereed), 93 <= N(18) <= 94, and a 94 needs a point on 4 lines whose 8 angular sectors are all triangles.
- Pseudoline version: same status. The Srirangam bound also covers pseudolines.
- No 94-triangle 18-line arrangement has been reported anywhere: OEIS (rev. #294, 2026-11-21), Wikipedia (last edit
  2026-09-12), MathWorld (2026-11-25), Parpalak-Utkin, the hackathon repos.

BEST KNOWN BOUNDS (k: lower / simple-arrangement upper / general upper, rigorous / remarks):
- 10: 25 / 25 / 25. Settled for all arrangements (PU 2611.03096; Srirangam independently).
- 11: 32 / 32 / 32. Settled for all arrangements (PU Thm 3.12; Papex SAT/LRAT); Savchuk 2025 handled simple perfect only.
- 12: 38 / 38 / 38. Settled; all 19 optima are non-simple (PU).
- 14: 54 / 53 (Blanc) / 54. Settled for all arrangements (PU exhaustive, 22.6 h x 32 vCPU; Maiorana 15 realizations;
  Srirangam independently).
- 16: 72 / 72 (Blanc) / 74 (Tamura). Simple case settled. Srirangam: <= 72 for multiplicity <= 3 (unrefereed).
  General case OPEN. OEIS lists "72 72 [Bader]" as exact, but the upper bound only holds for simple arrangements.
  Wikipedia correctly leaves k = 16 unproven.
- 18: 93 / 93 (Blanc) / 96 (Tamura; 95 from Clement-Bader is flawed; 94 claimed by Srirangam, unrefereed).
  General case OPEN.
- 20: 117 (PU, straight lines, 2 triple points) / 116 (Blanc) / 120 (Tamura). Srirangam: <= 117 for multiplicity <= 3.
  General case OPEN. OEIS "117 117" is again the simple-only BBL bound.
- 22: 143 (Savchuk) / 143 (Blanc) / 146 (Tamura). Simple case settled, general case OPEN. OEIS U = 144 is BBL, simple-only.
- 24: 172 (Savchuk) / 172 (Blanc) / 176 (Tamura). Simple case settled, general case OPEN. OEIS U = 173 is BBL, simple-only.
Under PU Conjecture 5.1 the true values would be 16: 72, 18: 93, 20: 117, 22: 143, 24: 172, all already attained.

METHOD OF LATEST SETTLED CASES / HEAVINESS OF k = 18:
- k = 11 (Savchuk 2025): SAT (Kissat) over "tables" (wiring-diagram-like local sequences). It covers only simple perfect
  pseudoline arrangements, plus Clement-Bader Lemmas 1-2 (now known to be flawed) to reduce to that case.
- k = 11 for all multiplicities: PU exhaustive wiring-diagram/word enumeration with a triangle budget, 5.8 h in plain
  mode or 12 s with prunings. Papex: SAT with LRAT-checked proofs, 4.5 h plus a cube tree.
- k = 12, 14 (PU): exhaustive enumeration of canonical words of non-simple wiring diagrams, with prunings P1-P7 proved
  lossless (App. C), then straight-line realization (and final polynomials for the non-stretchable ones). Node counts:
  - n = 10: 1.6e7
  - n = 12: 9e9 (39 min)
  - n = 14 (target 55, empty output): 6.6e12 nodes, 22.6 h x 32 vCPU
  Each step of +2 lines costs roughly 500-750x more, so n = 16 would be about 1e15-1e16 nodes and n = 18 about
  1e18-1e19 nodes. With current methods this is infeasible; Srirangam independently reports that budget pruning fails
  at n = 18 because most waste settles at the end of the sweep.
- k = 18 general upper bound (Srirangam): LP-weighted discharging/charging certificates (an extension of the BBL/Blanc
  counting argument), checked by DP. The residual all-8 fourfold case is handled by hand and AI-written credit
  arguments plus SAT cubes (281 of 416 Stage-2 cubes are UNSAT, the rest undecided, later closed by hand).
- Find-side: no 94 among 14,376 catalogued 93s or about 3,000 gallery arrangements, or in the MIT Open Math Challenge
  (AutoLab hill, 27 Sep - 2 Oct 2026). Every team topped out at 93. Srirangam's structure theorem says a 94 must
  contain a fourfold point with all 8 sectors triangular, so a symmetric-heuristic search for simple or triple-only
  arrangements cannot succeed: those classes are capped at 93.

QUERIES RUN (all 2026-11-27):
1. WebFetch en.wikipedia.org/wiki/Kobon_triangle_problem (table, refs)
2. WebSearch "Kobon triangles arXiv 2026"
3. WebSearch "Kobon triangle 11 lines SAT 32 Savchuk"
4. WebFetch arxiv.org/abs/2611.03096, 2607.29236, 2604.22035
5. WebFetch + curl OEIS A006066 (fmt=text, full entry rev #294)
6. curl/pdftotext arXiv PDFs: 2611.03096, 2507.07951, 2607.29236, 2604.22035, 0706.0723, 0801.2845; grep for bounds and 18
7. curl OEIS-hosted Clement-Bader draft (a006066.pdf)
8. Wikipedia raw wikitext + revision API (last 15 revisions)
9. WebSearch "Blanc best polynomial bounds number of triangles simple arrangement pseudo-lines"
10. WebSearch "Kobon triangles 18 lines 94 triangles"
11. WebSearch "Kobon triangle hackathon 2026 n=18"
12. WebSearch "\"K(18)\" Kobon 93 all arrangements fourfold point"
13. arXiv API: all:kobon (sorted by date); abs:triangles AND abs:pseudolines
14. Semantic Scholar API: citations of arXiv:0801.2845 (OK); citations of arXiv:2507.07951 (HTTP 429, not obtained)
15. WebSearch "tejstead Kobon triangles records"; curl math.tejstead.com (Heilbronn only; /kobon/ is 404)
16. curl zbmath.org/?q=kobon (HTML returned but not parseable; no useful result, treat as NOT CHECKED)
17. git clone github.com/srirangam-r/kobon_triangles; read README, NOVELTY, DISCLOSURE, proofs/STATUS.md,
    proofs/all8/after_deadline/README.md

SOURCES CHECKED:
- https://en.wikipedia.org/wiki/Kobon_triangle_problem : 93 known vs "improvement" 94 for k = 18. The 94 is the BBL
  simple-only bound, mislabelled. Last edit 2026-09-12; does not cite PU 2611 or Srirangam.
- https://oeis.org/A006066 (rev #294, 2026-11-21) : 18: ">= 93, U 94 [Bader]". Lists 16 and 20 as exact (72, 117).
  The U column uses the simple-only BBL bound. Savchuk's comment flags the Clement-Bader Lemma 1 flaw. Links the
  Anottra Zenodo (an asymmetric 93).
- https://arxiv.org/abs/2611.03096 : key paper. Only Tamura applies to non-simple arrangements. Exact values for
  n <= 14 even and for 11. Conjecture 5.1 gives 93 at n = 18.
- https://arxiv.org/abs/2607.29236 : odd-n enumeration method; nothing for k = 18.
- https://arxiv.org/abs/2604.22035 : 18*2^t+1 series (19, 37, ...); nothing on k = 18 itself.
- https://arxiv.org/abs/2507.07951 : Savchuk's SAT/table method; k = 11 simple perfect excluded; 22 >= 143, 24 >= 172.
- https://arxiv.org/abs/0706.0723 : BBL Thm 1.1 (n(n-7/3)/3) is for simple arrangements only.
- https://arxiv.org/abs/0801.2845 : Blanc's simple bound n(n-5/2)/3 gives 93 at n = 18, so the simple case is settled.
- https://oeis.org/A006066/a006066.pdf : Clement-Bader draft gives 95 at n = 18; its Lemma 1 argument is flawed.
- https://mathworld.wolfram.com/KobonTriangle.html (updated 2026-11-25) : lists N(20) >= 117 and omits 18; notes the
  Clement-Bader gap; Blanc's bound stated for simple arrangements.
- https://www.sop.tik.ee.ethz.ch/people/baderj/other.html : Bader's 93 for 18 lines (3-fold symmetric) with upper bound 96.
- https://github.com/srirangam-r/kobon_triangles : unrefereed AI-assisted claim of <= 94 general and <= 93 for
  multiplicity <= 3; K(18) = 93 still open (H >= 2 case).
- https://github.com/papexlabs/kobon-triangles : a(11) = 32 by SAT + LRAT (AI-produced, human-signed).
- https://github.com/Rohith18p/rsi-kobon-triangles : MIT Open Math Challenge 2026 (AutoLab); n = 18 gives 93 (a tie);
  n = 39 gives 470.
- https://github.com/yhinai/openmath : Lean check of a 93-face 18-line arrangement; no new claim.
- https://github.com/pjdurden/kobon-duel : two-agent debate; no result.
- https://github.com/grandchallenge/MATHSOLVE/pull/457 : OPENMATH-2026 work package baseline; no claim.
- https://github.com/parpalak/nonsimple-arrangements : code/data for 2611.03096; nothing for n >= 16.
- https://zenodo.org/records/20706766 : Liu, symmetry of n = 28 optima; not relevant to 18.
- https://doi.org/10.5281/zenodo.22878542 (Anottra, asymmetric 93 for n = 18) : redirect not followed; known only
  from the OEIS link title.
- https://math.tejstead.com : Heilbronn only, no Kobon records page.
- zbMATH: query attempted, results not parseable, so NOT CHECKED.
- Semantic Scholar forward citations of Savchuk 2507.07951: rate-limited (429), NOT OBTAINED. Forward citations of
  Blanc 0801.2845 were obtained: only PU 2604.22035 and unrelated papers. Forward tracing was done instead through the
  OEIS/MathWorld updates of Nov 2026 and the arXiv API.

NOTES:
- Statement fix: the target "decide N(18) in {93, 94}" is valid only if you accept Srirangam's unrefereed certificate.
  Against the published literature the honest gap is 93..96 (or 93..95 if Clement-Bader can be repaired).
  Any work on 18 must allow multiple points: for simple arrangements and for triple-only arrangements it is already
  closed at 93 (Blanc; Srirangam, unrefereed).
- Find-side: a 94 must contain a 4-fold point with all 8 sectors triangular (Srirangam). It would also disprove
  Parpalak-Utkin Conj. 5.1. No such near-configuration is known.
- Prove-side: exhaustive enumeration at n = 18 is about 1e5-1e7 times beyond the n = 14 run (22.6 h x 32 cores).
  The realistic routes are (a) independently verifying or refereeing Srirangam's <= 94 certificates and closing the
  H >= 2 all-8 cases, or (b) proving PU Conjecture 5.1. Either is a large-scale effort, so tractability is low.
- A cheaper, publishable side contribution is an independent check of Srirangam's claimed results. If they hold, the
  OEIS/Wikipedia entries for 16, 20, 22, 24 are mislabelled as exact or as bounded by BBL.
