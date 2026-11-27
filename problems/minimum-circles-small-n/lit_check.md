# Lit check: minimum-circles-small-n (Erdős #506)

Checked 2026-11-27 by lit-checker.

```
VERDICT: SOLVED. The solution is claimed by three independent AI-assisted groups in Aug–Oct 2026, with one
         Lean formalisation of the exact canonical statement. None is refereed yet, and the site status is not updated.
         Confidence that the stated values are correct: high (several independent groups agree).
```

## Exact statement

erdosproblems.com/506, verbatim: "What is the minimum number of circles determined by any $n$ points in
$\mathbb{R}^2$, not all on a circle?" Source: [Er61, p.245].

The site notes that some non-degeneracy condition is intended: "probably either that not all the points are on a
line, or the stronger condition that no three points are on a line."

The standard reading, used by Elliott, by the Formal Conjectures `506.lean` and by all 2026 papers, is "not all
collinear and not all concyclic". A circle counts if it passes through ≥3 of the points, and collinear triples
contribute nothing.

Conjectured/known value: F(n) = 1 + C(n−1,2) − ⌊(n−1)/2⌋. It is attained by a circle carrying n−1 points (in
antipodal pairs) plus its centre.

Site status: "decidable" (open for small n). The DB entry dates from 2025-08-31; the page was edited 1 Feb 2026.
It is **not updated** for the 2026 solutions.

## CITATION(S)

- **Liyan Wang, "Circles determined by planar point sets", arXiv:2608.19844** (20 Aug 2026; includes Lean 4 and
  exact verification code). Thm 1.2: for every n ≥ 4, c(n) = F(n), except **c(6)=8, c(7)=11, c(8)=17**. Also solves
  the no-three-collinear variant, which has a single exception.
- **Rafał Wrona, review package github.com/rafalwronapl/erdos506-review-package-2026-08-16** (proof claim on the
  site, 2026-08-20; OpenAI Codex/GPT-5.6 assisted).
  - Lean 4.30 theorem `Erdos506.erdos_506 (n) (hn : 4 ≤ n) : IsLeast {…} (v1Target n)`. It has the same predicate as
    google-deepmind/formal-conjectures `ErdosProblems/506.lean`: Finset in EuclideanSpace ℝ (Fin 2), ¬Collinear,
    ¬Cospherical, and `numCircles` = ncard of spheres with ≥3 points.
  - v1Target = 8, 11, 17 at n = 6, 7, 8, and F(n) otherwise.
  - The README reports only the standard axioms. My grep found no `sorry`, `axiom` or `native_decide` in 445 .lean
    files.
  - **I did NOT build it** (no Lean toolchain for 4.30 here; 7 GB RAM).
  - Values: (f(4),…,f(8)) = (3,5,8,11,17), and F(n) for n ≥ 9 (n=9: 25, 10: 33, 11: 41, 12: 51, 13: 61, 14: 73).
- **S. Cambie, D. Paliy, R. Wrona, "Short Proofs for the Minimum Number of Determined Circles", arXiv:2610.18918**
  (12 Oct 2026). Short human-readable proofs of f(8)=17 (inversion plus a seven-point line lemma) and of f(n)=F(n)
  for all n ≥ 15 (Melchior + Langer). It calls #506 "recently completed" and cites the finite cases 9–14 to
  Wrona/Wang/Paliy.
- Classical:
  - P. D. T. A. Elliott, "On the number of circles determined by n points", Acta Math. Acad. Sci. Hungar. 18
    (1967) 181–188. He claimed ≥ C(n−1,2) for n > 393.
  - G. Purdy & J. W. Smith, "Lines, circles, planes and spheres", DCG (2010), arXiv:0907.0724. They corrected the
    bound to F(n) for n > 393.
  - V. Bálint & A. Bálintová, Acta Math. Hungar. 63 (1994) 283–289. They stated the same corrected bound, and
    k ≥ (15n(n−1)+1678)/266 for n ≥ 6.
  - Jucovič: small values for 4 ≤ n ≤ 6 and f(7) ≥ 10 (cited by Cambie–Paliy–Wrona).
- On the brief's question "Zhang? Lin–Lin?": the n > 393 result is **Elliott 1967, corrected by Purdy–Smith**. No
  Zhang or Lin–Lin result settles it. The ordinary-circles structure theorem (Lin–Makhul–Mojarrad–Schicho–
  Swanepoel–de Zeeuw, DCG 2018) concerns ordinary circles for large n. It is cited by Wang but is not the 393
  threshold.

## WHAT REMAINS OPEN

Nothing in the main problem, if the 2026 claims hold. The answer is c(n) = F(n) for n ≥ 4 except n = 6, 7, 8,
where c = 8, 11, 17.

What is missing is refereeing and site acceptance. All three sources are unrefereed and AI-assisted. Wang and Wrona
agree independently, and the Cambie–Paliy–Wrona note gives a short check for n=8 and n ≥ 15. The middle range
9 ≤ n ≤ 14 rests on the longer manuscripts (Wang; Wrona with Lean).

The scout's open range "9 ≤ n ≤ 393" is **closed**. It was indeed a finite problem, and it has been finished.

## BEST KNOWN BOUNDS / PARTIAL RESULTS

- Forum (mzn, 18 Aug 2026): m(5..8) = 5, 8, 11, 17 by exhaustive design enumeration plus a Fano non-realisability
  argument at n=7. StijnC's 18-circle example at n=8 (1 Sep 2026; the thread order is odd) is superseded by 17.
- Segre: the cube projection breaks C(n−1,2) at n=8.

## QUERIES RUN (all 2026-11-27)

- curl erdosproblems.com/506, /forum/discuss/506, /forum/thread/506/proof-claims, /history/506,
  /forum/proof-claims/213/comments. WebFetch got a 403, so curl with a browser UA was used.
- WebSearch: unavailable (session budget exhausted; the three attempted queries for #634 were refused). **No Google
  or Scholar web search was performed for #506.**
- Semantic Scholar API: forward citations of arXiv:0907.0724 (Purdy–Smith). These returned 2608.19844 and
  2610.18918 (both 2026), plus older ordinary-hyperplane papers. Title searches were rate-limited (429).
- arXiv abs + PDF: 2608.19844, 2610.18918.
- arXiv listing searches ("circles determined", "ordinary circles", "Erdős 506"): returned empty or rate-limited,
  so no results.
- GitHub: rafalwronapl/erdos506-review-package-2026-08-16 (README, STATUS.md, CURRENT_STATE.md, Canonical.lean,
  Targets.lean, AxiomsAudit.lean, plus a grep for sorry/axiom). google-deepmind/formal-conjectures
  ErdosProblems/506.lean.
- teorth/erdosproblems problems.yaml, entry 506.

## SOURCES CHECKED

- erdosproblems.com/506: statement; Elliott/Purdy–Smith/Bálint notes; "appears to remain open for small n".
- forum/discuss/506: 4 comments. These are mzn's exact values for n ≤ 8 and the n=9 reduction, StijnC's n=8
  configuration with 18 circles, Peysakhov on the Purdy–Smith correction, and Lewys.
- Proof claim #213 (Wrona): full solution. Its 1 comment is from StijnC: "I… [have] a much shorter paper which had
  the same result". This became the joint arXiv:2610.18918.
- formal-conjectures 506.lean: `erdos_506` is tagged "research open"; `large_n` (n > 393) is tagged "solved". Not
  updated.
- teorth YAML: state "decidable", last_update 2025-08-31, proof_claims: 2.
- arXiv:2608.19844 (Wang): full determination, Thm 1.2.
- arXiv:2610.18918 (Cambie–Paliy–Wrona): short proofs; "recently completed solution".
- arXiv:0907.0724 (Purdy–Smith): the correction of Elliott (known from site and forum; not re-read in full).

## NOTES

- Statement nuance: under the literal "not all on a circle" with collinear sets allowed, the answer is trivially 0.
  Every 2026 work uses "neither collinear nor concyclic". The no-three-collinear variant is also solved (Wang;
  Wrona's V3: f(8)=20, else 1+C(n−1,2)).
- No remaining research target here. At most, someone could independently rebuild Wrona's Lean project or referee
  the n=9..14 cases. **Recommend dropping this problem from the pipeline.**
