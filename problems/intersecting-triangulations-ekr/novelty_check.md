# Novelty re-check: intersecting-triangulations-ekr (Kalai–Meagher, N = 10 and N = 11)

Date: 2026-11-27. Mode: Section 6.2 novelty re-check.

## Claim under test

1. alpha(KG(T_10)) = 429 = C_7. That is, every intersecting family of triangulations of the convex 10-gon has at most 429 members.
2. The only extremal families at N = 10 are the 10 ear-stars (Ellis's strict version).
3. Both are established by exact SAT computation with drat-trim-checked DRAT certificates.
4. N = 11 (alpha = 1430) is claimed too, but is uncertified.

```
VERDICT: NEW (confidence: medium-high).
  I found no source, published or informal, that computes or states alpha(KG(T_N)) for N >= 10, or the
  uniqueness of the extremal families for any N >= 8. The strongest prior computation is still the single
  OSSS sentence. It covers N <= 9, gives no code or data, and states the EKR inequality only; strictness is
  only "suggested".

  Caveat on significance: this is a finite-case verification, not a proof. The N = 10 case was publicly
  flagged as a target on 2026-11-25 (ndesmo/leaning #27), and as of today nothing has been posted there.

CITATION(S) (prior art that bounds the novelty):
  [OSSS] Olarte, Santos, Spreer, Stump, "The EKR property for flag pure simplicial complexes without boundary".
         arXiv:1710.02518 v1 (6 Oct 2017) and v2 (16 Apr 2018); JCTA 172 (2020) 105205, doi:10.1016/j.jcta.2019.105205.
         Both arXiv versions have the same sentence: "We have computationally verified that for every n, m with
         n + m <= 8 and for every irreducible root system of rank n-1, the complex C(m,Phi) is pure-EKR."
         Type A_{n-1} with m = 1 is the (n+2)-gon, and n <= 7 gives N <= 9.
         v2 says "results unchanged". The Sydney preprint (maths.usyd.edu.au 2019/olarte-18.pdf) is v2 verbatim
         and has the same sentence.
         I did NOT read the journal (ScienceDirect) full text, because it is paywalled. No later arXiv version exists.

WHAT IS NEW:
  - N = 10: the EKR bound 429, and strict EKR (only the 10 ear-stars), both DRAT-certified. Not in any source found.
  - N = 8, 9: certified uniqueness/strictness. OSSS checked only pure-EKR, i.e. the bound, and stated that
    strictness is "suggested" by their computations. Also new: the first published, reproducible certificates
    for N <= 9.
  - N = 11: also unrecorded anywhere, but it is uncertified here, so it should not be claimed as established.
WHAT IS NOT NEW: the bound for N <= 9 (OSSS, computational) and the proof for N <= 7 (OSSS Thm 1.7).
```

## QUERIES RUN (all on 2026-11-27)

**arXiv**
- Direct PDF downloads with pdftotext and grep:
  - 1710.02518v1, 1710.02518v2 (no v3 exists)
  - 2610.39116v1, 2510.27689v1, 2604.21888v1, 2107.06371 (v8, the latest)
- Abs-page version histories: 1710.02518, 2510.27689, 2604.21888, 2107.06371, 2610.11426, 2610.39116
- arXiv export API, sorted newest first:
  - all:"intersecting triangulations"
  - abs:triangulations AND abs:intersecting
  - abs:Kneser AND abs:triangulations
  - abs:Erdos AND Ko AND Rado AND triangulations
  - abs:associahedron AND abs:intersecting
  - abs:"cluster complex" AND abs:EKR
  - abs:triangulations AND Kalai AND conjecture

**Semantic Scholar API** (forward citations)
- arXiv:1710.02518, 2510.27689, 2610.39116 (0 citing papers)
- arXiv:2604.21888 was rate-limited (HTTP 429) twice; NOT obtained

**zbMATH Open API**
- search "intersecting triangulations"
- ti:"EKR property for flag" gives Zbl 1433.05311
- rf:7172405 (documents citing OSSS) returns 4 documents

**StackExchange API**
- MO /questions/114646 (body), /answers, /comments, /linked
- MO search "intersecting triangulations"
- math.SE search "intersecting family triangulations"

**GitHub (gh)**
- ndesmo/leaning: issue 27 with its comments and timeline, PR 50, all PRs, branches, recent commits, PROBLEMS.md P7
- google-deepmind/formal-conjectures: recursive tree, plus a shallow clone grepped for
  triangulation|Kalai|114646|Meagher|intersecting famil
- openai/math: blobless clone; all 761 preprint directory names plus CONTENTS.md (648 KB), README.md, history.md,
  overview.tex, grepped for triangulat|kneser|meagher|associahed|EKR|Erdos-Ko-Rado

**Zenodo API**
- "intersecting triangulations" OR "intersecting families of triangulations" OR "Kalai-Meagher": 0 hits

**OEIS JSON search**
- "intersecting triangulations"; triangulations "common diagonal"; "Kneser triangulations"; "triangulations independence number"

**Wikipedia**
- EKR theorem article raw wikitext grep
- search API: "intersecting" triangulations Kalai

**Google Scholar**
- "intersecting family of triangulations": blocked or empty response; NOT checked

**WebSearch (US engine)**
1. OpenAI 722 manuscripts mathematical results list October 2026
2. "intersecting" triangulations convex polygon 10-gon largest family 429
3. Kalai Meagher conjecture triangulations Kneser graph independence number computation
4. "intersecting families of triangulations"
5. Erdős–Ko–Rado triangulations SAT solver computer verification associahedron pure-EKR decagon
6. "triangulations" "Kneser graph" independence number 1430 OR "n=10" OR "10-gon" Catalan
7. Kalai intersecting triangulations conjecture AI solved 2026
8. "Kalai-Meagher" conjecture
9. github intersecting family triangulations polygon maximum independent set Kneser SAT Kalai conjecture code
10. "pure-EKR" associahedron OR "cluster complex" verified computer 2025 OR 2026
11. Godsil Meagher "Erdős–Ko–Rado Theorems: Algebraic Approaches" triangulations polygon open problem
12. Karen Meagher triangulations intersecting Erdős-Ko-Rado polygon conjecture

**Kalai's blog (curl, text extraction)**
- /ai/ page
- WordPress search ?s=triangulations and ?s=intersecting+triangulations
- Posts 2026-02-03, 2026-10-07 (full text including comments), 2026-11-20 (Chvátal), 2012-11-27 archive

**Other WebFetch/curl**
- aimath.robertj1.com (AI-claims tracker; WebFetch)
- combcon.github.io/slides/MZ-poster.pdf
- uregina.ca/~meagherk/ACC.pdf

## SOURCES CHECKED (one-line finding each)

**OSSS and its versions**
- arXiv:1710.02518 v1 and v2, plus the usyd preprint (= v2): the computational check covers N <= 9 (pure-EKR only, no data or code). The heptagon/octagon counterexamples concern 2- and 3-intersecting variants. Nothing about N = 10.
- JCTA journal version: not read (paywall). v2 says "results unchanged" and no later arXiv version exists, so a change is unlikely.

**Ellis survey**
- arXiv:2107.06371 v8 (Ellis survey; Surveys in Combinatorics 2022), Sec. 5.4, Conj. 5.20: "completely open". It gives only the trivial C_{n-2}/2 bound and has no computational remarks.

**Leader–Tan**
- arXiv:2610.39116 v1 (Leader–Tan, 29 Oct 2026): proves only special cases (fixed vertex, D-intersecting, ear-intersecting). Its concluding remarks call the full conjecture open.
- No small-N computation is mentioned. It does not even cite OSSS.
- Semantic Scholar shows 0 citing papers.

**Molnar–Pohoata–Zheng(–Zhu)**
- arXiv:2510.27689 v1 (MPZZ): Section 5.1 states the Kalai–Meagher conjecture as Conj. 5.1 (open) and gives no alpha values for any N.
  - The only "computational evidence" remark (p. 3) is about deleting vertices while keeping chi.
  - Citing papers: 2604.21888 and 2610.11426 only.
- arXiv:2604.21888 v1 (MPZ, Hamiltonicity): mentions alpha only in the intro for set Kneser graphs. No triangulation alpha computations.
- arXiv:2610.11426 (associahedron chromatic number): about the flip graph. Irrelevant to alpha(KG(T_n)).
- combcon MZ poster (Zheng): lists "Conjecture 9 (Kalai–Meagher, 2012)" as an open problem, with no computed values.

**Meagher**
- uregina.ca/~meagherk/ACC.pdf (Meagher, ACC Dec 2025 slides): poses "what is the largest family of intersecting triangulations?" and cites MO 114646, with no computations.
- Note: one slide defines intersection as sharing a common *triangle*, which is a different problem; another slide counts "short edge" stars, i.e. diagonal intersection.

**MathOverflow 114646** (SE API; last edit 2024-11-28)
- 1 answer (Frost 2017, partial observation only) and 9 comments (2012–2021).
- No computation, no N = 10 value, no counterexample.
- The only linked question, 130896, is about counting isomorphism classes; irrelevant.

**zbMATH**
- Papers citing OSSS: Bulavka–Woodroofe strict EKR for SCM near-cones (2023); Gated independence (2024); k-wise L-intersecting for complexes (2024); Restricted intersecting families on simplicial complexes (2021).
- Judging by summaries and scope, none of them computes the triangulation case. The full texts of the last two were not read, since zbMATH withholds them for licence reasons.

**ndesmo/leaning**
- Issue #27, opened 2026-11-25: "First target: compute the largest intersecting family for the 10-gon". It has 0 comments and is open, labelled moonshot.
- PR #50 (2026-11-26) adds an "explorer" agent role and names P7 as the next moonshot after P11.
- No explore/ branch exists for triangulations. The only explore branch is explore/smooth-colouring, and no commits mention triangulations.
- So there is no result yet, but an AI-agent project is actively targeting exactly this case: a scoop risk if we delay.

**formal-conjectures** (google-deepmind, HEAD 2026-11-27)
- The conjecture is NOT formalized there. There is no file mentioning triangulations, Kalai–Meagher or MO 114646.

**openai/math** (Oct 2026 release, 761 preprint dirs, last push 2026-11-25)
- No manuscript on intersecting triangulations, the Kneser graph of triangulations, or associahedron EKR.

**Kalai's blog**
- 2026-02-03: "This conjecture is still open".
- 2026-10-07: its list of OpenAI results connected to blog posts does not include this problem (the only "Triangulations" mention is Barnette's conjecture). Comments up to 2026-11-26 do not mention it.
- 2026-11-20 (Chvátal post): no mention of triangulations.

**Other trackers**
- aimath.robertj1.com AI-claims tracker (833 entries, last update 2026-09-28): no entry.
- Zenodo: 0 hits.
- OEIS: no sequence for the maximum intersecting family of triangulations.
- Wikipedia EKR article: no mention.

## NOTES

- **Exact statement.** The claim matches Kalai's MO statement (intersection = common diagonal; bound |T_{n-1}| = C_{n-3}). The uniqueness part is Ellis's strict version (Conj. 5.20), not Kalai's original; label it accordingly.
- **Meagher's alternative definition.** Meagher's 2025 slide uses "common triangle" intersection. If anyone cites Meagher, make sure the definitions agree. Our result is for common diagonals.
- **Novelty is modest but real.** The literature explicitly treats N <= 9 as the computational frontier. No source gives N = 10, and no source gives any strictness/uniqueness verification.
- **Recommendation.** Publish the N = 10 certificate (with checker) promptly, given the active ndesmo/leaning target. Present N = 11 only as an uncertified computation unless a checked DRAT proof is produced.
- **Unchecked sources.** Google Scholar (blocked), the JCTA full text (paywall), and Semantic Scholar citations of 2604.21888 (rate-limited) were not checked. These are the residual risks behind "medium-high" rather than "high".
