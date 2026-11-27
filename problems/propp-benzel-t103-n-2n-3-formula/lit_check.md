# Lit check: Propp Problem 6, T_103(n, 2n-3) (checked 2026-11-27)

VERDICT: SOLVED. A complete proof was posted Aug–Sep 2026 in an unrefereed preprint by Alex Chengyu Li. It comes with a Lean 4 formalization that says it is kernel-only (trust=0). I read the whole proof and it looks correct. I numerically checked its final summation for all n <= 19, and I independently brute-forced T_103(n,2n-3) for n <= 10. Propp's status page has not been updated and still says "Open", but it was last modified on 2025-08-06, before the preprint appeared.

## Exact statement (pinned from the arXiv source of 2206.06472, file arxiv-revised.tex, lines 538–542)
"Problem 6: Is is true that T_{103}(n,2n-3) = (3n+3)(3n-7)!/(n-5)!(2n-1)! for n >= 5? (The formula also works for n=3 and n=4 if one treats 1/(-1)! and 1/(-2)! as 0.) Equality has been verified for 5 <= n <= 16."
- The (a,b)-benzel is the set of cells whose barycentric centres (i,j,k), with i+j+k=1, satisfy -(a-1) <= j-i, k-j, i-k <= b-1.
- T_ijk counts tilings where the right stone is allowed iff i=1, the left stone is allowed iff j=1, and k bone orientations are allowed. So T_103 means right stones plus all three bones.
- Values for n=5..: 2, 21, 168, 1224, 8550, 58443, ... These are not in OEIS (searched 2,21,168,1224,8550: no results).
- Equivalent form with m = n-5: T = 3(m+6)/(2m+9) · C(3m+8, m) = 2C(3m+8,m) - C(3m+8,m-1).

## CITATION(S)
1. **A. C. Li, "Finite-Defect Path Models for Peripheral Benzel Tilings: Propp's Problem 6 and the First Defect Diagonal".** Zenodo preprint, concept DOI 10.5281/zenodo.22057378. Versions:
   - v1, 2026-08-22 (10.5281/zenodo.22057379), titled "Peripheral Benzel Tilings with Right Stones and Three Bone Orientations"
   - v4, 2026-08-26 (10.5281/zenodo.22113728)
   - v6, 2026-09-05 (10.5281/zenodo.22315333), the latest
   - Also on SSRN: 10.2139/ssrn.7344859
   - Lean 4 code: github.com/crabsatellite/peripheral-benzel-tilings; Zenodo software concept 10.5281/zenodo.22079396
   - Theorem 1.1 proves the formula for every n >= 5. Theorem 6.2 also gives an algebraic GF for the next diagonal, T_103(a, 2a-4).
2. **A. Ferudun, "A Partial Answer to Propp's Problem 7 ..."** Zenodo 10.5281/zenodo.23483633, 2026-10-19. It explicitly credits "unrefereed preprints of 2026 (by A. C. Li ...)" for the row (n,2n-3). This is third-party acknowledgement that the claim exists, but not an independent check of it.

### How Li's proof works (my reading of v6)
1. **Tile counts.** The Conway–Lagarias invariant plus area give (n-5)(n-2)/2 right stones and 3(n-2) bones.
2. **Owners.** Partition the cells into periodic 3-cell "owners", using the right-stone phase with q-r ≡ t mod 3 and t = n-2. The owners meeting the benzel form the simplex Δ_t. The three corner owners are deficient: each has only 2 cells.
3. **Energy rigidity.** A linear label energy assigns total energy 3t to the benzel. Each tile has energy 0, 1, 3 or 4. Comparing totals forces every stone to be in phase, and every bone to be a 2-owner, label-preserving directed edge.
4. **Directed Y.** Tilings correspond bijectively to three labelled lattice paths in Δ_t. The paths start at the three corners, meet only at one interior sink, and each uses two allowed step directions.
5. **Fixed-sink count.** For a fixed sink there are two last-step chiralities. Each gives a product of three reflection-principle (ballot) counts:
   - P(x,y,z) = ∏_cyc C(2x+y+2, x)
   - Q(x,y,z) = ∏_cyc [C(2x+y+2, x) - C(2x+y+2, x-1)]
6. **Summing over sinks.** A multivariate Lagrange–Good constant-term evaluation, with T = 1 + tT^3, gives the generating function Σ(P+Q) t^m = T^9 (3-T)/(3-2T). Ordinary Lagrange inversion then yields Propp's formula.

### My checks
- **Step-by-step read.** I read Sections 2–6 of v6 line by line and found no gap. The local-coverage cases (o,i) ∈ {(1,1),(0,3)} are handled, the corner-sink case P=1 is excluded explicitly, and the non-intersection argument for independently chosen arms uses the boundary-first-arrival observation.
- **Summation step.** In Python I computed Σ_{x+y+z=m}(P+Q) for m = 0..14 (n = 5..19). It matched (3n+3)(3n-7)!/((n-5)!(2n-1)!) exactly every time.
- **Independent brute force.** My own exact-cover memoized search over the literal benzel definition gave T_103(n,2n-3) = 0, 0, 2, 21, 168, 1224, 8550, 58443 for n = 3..10. These match the formula and Propp's table.
- **Faithfulness of the Lean statement.**
  - The main theorem is `BenzelProblem6Kernel.manuscript_main_theorem_proved : 5 ≤ n → (type103TilingCount n : ℚ) = (3n+3)·(3n-7)!/((n-5)!(2n-1)!)`.
  - `type103TilingCount` is Fintype.card of finsets of placements inside the benzel that cover every cell exactly once.
  - `inPeripheralBenzel` uses the bounds 1-n ≤ j-i, k-j, i-k ≤ 2n-4 with k = 1-i-j, which is exactly Propp's definition at (n, 2n-3).
  - The prototiles are stone {(0,0),(1,0),(0,1)}, which is Propp's (2,2)-benzel, i.e. the right stone, plus bones in the (1,0), (0,1) and (1,-1) directions.
  - The statement is faithful.
- **Lean source scan.** A grep of all 511 .lean files found no `sorry`, `admit`, `native_decide`, `axiom`, `implemented_by` or `extern`.
- **Not done: building the Lean project.** There is no Lean toolchain here, and building Mathlib v4.16 is heavy. "Compiles with --trust=0" is therefore the author's claim, not something I verified.

### Caveats
- The paper is unrefereed, posted on Zenodo and SSRN only, not on arXiv. The author describes themself as an independent researcher (GitHub crabsatellite, 154 repos). Many quick versions (v1–v6 in two weeks) plus a big Lean audit suggest heavy AI assistance, though that is not stated.
- Even so, the mathematics is short, checkable and, in my reading, correct. The Lean statement is faithful.

## WHAT REMAINS OPEN
Nothing remains open for Problem 6 itself. Possible follow-on directions:
- Other peripheral diagonals b = 2a-d with d >= 5. Li proves a finite-defect count binom(k,2) or binom(k+1,2) for d = 3k or 3k+1 in the nonoverlap range, but enumerates only d = 3 and d = 4.
- The central diagonals of T_103.
- Problem 7: existence of type-103 tilings in general.

## BEST KNOWN BOUNDS / PARTIAL RESULTS
- Before 2026: verified for n <= 16 (Propp).
- Scout's source, Zenodo 20367030: "The Clankers", "Advances on Propp's benzel problems: exact-cover windows, shell recursions, and diagonal families". It only gave the lower bound 2·3^(n-5). **The record is now deleted.** The Zenodo API returns HTTP 410 "Record deleted", with note "User was blocked", removed 2026-10-30, reason "out-of-scope". It should not be cited.
- Now superseded by Li's full proof.

## Sibling problems (as of 2026-11-27)
From Propp's status page (last modified 2025-08-06; it says "as of June 2025"), plus 2026 preprints I found.

| Problem | What it asks | Status | Who / how |
|---|---|---|---|
| 1 | Formula for T_003(k(3k-1)/2, k(3k+1)/2) | Open | — |
| 2 | T_012(3n,3n) = 2^n n! | Solved | Defant–Li–Propp–Young, "Tilings of benzels via the abacus bijection", Combin. Theory 3(2) 2023, arXiv:2209.05717. Uses James's abacus / ribbon tilings: stones+bones become 3-ribbon tilings of skew shapes. |
| 3 | T_012(3n+1,3n+2) = 2^n n! | Solved | Same paper as Problem 2 (DLPY). |
| 4 | Type-013 tilings exist when the Conway–Lagarias invariant is <= 0 | Open per Propp's page; claimed solved in a 2026 preprint | A. C. Li, "An Explicit Collar Recursion for Type-013 Benzel Tilings", Zenodo 10.5281/zenodo.22834418 (2026-09-18), SSRN 10.2139/ssrn.7410520. Lean formalization at Zenodo 10.5281/zenodo.22306077. Unrefereed. |
| 5 | Product formula for T_102(n+3k, 2n+3k-1) | Solved | Defant–Foster–Li–Propp–Young, "Tilings of benzels via generalized compression", SIAM J. Discrete Math 39(1) 2025, arXiv:2403.07663. Compression turns k-ribbon tilings into (k-1)-ribbon tilings, reducing to perfect matchings. |
| 6 | This problem | Claimed solved, 2026 preprint | A. C. Li, as above. Method: energy rigidity, then three non-intersecting ballot paths, then Lagrange–Good. |
| 7 | Type-103 tilings exist when the invariant is >= 0 | Open; partial results | Ferudun (Zenodo 10.5281/zenodo.23483633, 2026-10-19): an infinite family (4D-3, 5D-3), plus a computer check for \|a-b\| <= 7 and max(a,b) <= 60. Li covers the row (n,2n-3); the deleted Clankers record covered a window. |
| 8 | Second-quotient formula for T_112(3n,3n) | Solved | Byun–Ciucu–Lee, "Propp's benzels and Lai's nearly symmetric hexagons with holes", Electron. J. Combin. 32(4) (2025) #P4.35, arXiv:2406.18419. First compress (DFLPY) to Aztec-triangle-type perfect matchings, then a new factorization theorem for nearly symmetric regions and Kuo-condensation-style identities. |
| 9 | Formula for T_112(3n+1,3n+1) | Solved | BCL, same paper. |
| 10 | Formula for T_112(3n+1,3n+2) | Solved | BCL, same paper. |
| 11 | Formula for T_112(3n-1,3n) | Solved | BCL, same paper. |
| 12 | T_112(n+2,2n+1) = large Schröder numbers | Solved | DFLPY, compression. |
| 13 | T_112(n+2,2n) = royal paths | Solved | DFLPY, compression. |
| 14–18 | T_113 (both stones, three bones): "= 1" plus 2-adic continuity questions | Open | No 2026 claims found. |
| 19 | 2-flip connectivity of stones-and-bones tilings | Open | — |
| 20 | 2-adic convergence of stone tilings of T_n | Open | — |

Additional notes on siblings:
- Kim–Propp, "A pentagonal number theorem for tribone tilings", EJC 30(3) 2023 #P3.26, arXiv:2206.04223: tilings by bones only.
- An unpublished "Tilings of benzels via the Stanton–White bijection" (Li?, Propp, Young) appears in Semantic Scholar; no arXiv id.

## QUERIES RUN (all on 2026-11-27)
1. curl https://faculty.uml.edu/jpropp/benzels.html (Propp status page)
2. curl arXiv e-print 2206.06472 (source); grep for Problem 6, definitions, and all 20 problems
3. WebSearch: "Propp benzel trimer covers T_{103} problem 6 solved"
4. WebSearch: "benzels tilings stones bones 2025 2026 arXiv"
5. Semantic Scholar API: citations of arXiv:2206.06472 (5 results)
6. curl arXiv e-prints 2403.07663, 2406.18419, 2209.05717; grep for "Problem 6", "103", "open"
7. OEIS search seq:2,21,168,1224,8550 (fmt=text) → No results; JSON search for 21,168,1224,8550,58443 → null
8. Zenodo API records/20367030 → 410 deleted (tombstone)
9. Zenodo API search q=benzel; q="Propp" benzel; q="Advances on Propp" → nothing relevant (the Zenodo full-text index missed Li's records)
10. OpenAlex: title search for 2206.06472 (W4401356004, 8 citations); filter cites:W4401356004; search "benzel tilings" → this found Li's and Ferudun's 2026 records
11. arXiv API: abs:benzel → only 2209.05717, 2206.06472, 2403.07663 (no 2025–26 arXiv benzel papers)
12. Zenodo API: records 22057379, 22110689, 22110882, 22113719, 22113728, 22119064, 22295891, 22315333, the concept 22057378 version list, 22306022→22834418, 23483632→23483633, 22306076→22306077
13. GitHub API: repo crabsatellite/peripheral-benzel-tilings and user crabsatellite; shallow clone; grep of the Lean main theorem, definitions, and sorry/axiom
14. WebSearch "Alex Chengyu Li" benzel and "Propp's Problem 6" benzel tilings proof: **NOT RUN**, because the session's web-search budget was exhausted (200/200)
15. Google Scholar "cited by" and zbMATH: **not accessed**. OpenAlex and Semantic Scholar were used instead.

## SOURCES CHECKED
- https://faculty.uml.edu/jpropp/benzels.html — Problem 6 "Open" (as of June 2025; page last modified 2025-08-06). Lists 2, 3 (DLPY); 5, 12, 13 (DFLPY); 8–11 (BCL) as solved.
- arXiv:2206.06472 (source, Jan 2024 revision) — exact statement and definitions above; table of T_103(a,b) for a,b <= 10.
- arXiv:2209.05717 (DLPY, abacus bijection) — solves 2 and 3; no mention of Problem 6.
- arXiv:2403.07663 (DFLPY, generalized compression) — solves 5, 12, 13; restates 8–11; no mention of 6.
- arXiv:2406.18419 v3 (BCL; EJC 32(4) #P4.35) — solves 8–11; no mention of 6.
- arXiv:2206.04223 (Kim–Propp) — bone-only (tribone) tilings; not relevant to 6.
- Zenodo 20367030 (The Clankers) — DELETED 2026-10-30 (user blocked). Content not accessible.
- Zenodo 22057379 / 22079452 / 22098565 / 22113728 / 22184979 / 22315333 (Li, v1–v6) — claims and gives a full proof of Problem 6. I read v6 in full through the proof of Theorem 1.1; it appears correct.
- Zenodo 22110689 / 22110882 / 22113719 / 22119064 / 22295891 (Li, software) — Lean releases; author-reported audit with 20 Problem 6 labels.
- github.com/crabsatellite/peripheral-benzel-tilings — Lean main theorem statement is faithful; no sorry or axioms in the source. Build not run.
- SSRN 10.2139/ssrn.7344859 — same paper (listed via OpenAlex; not opened).
- Zenodo 23483633 (Ferudun) — Problem 7 partial; credits Li for the (n,2n-3) row.
- Zenodo 22834418 / 22306077 (Li) — claims Problem 4 solved, with Lean.
- OEIS — the sequence is not present.

## NOTES
- **Status-page lag.** Propp's page still lists Problem 6 as open, but it predates Li's preprint. The scout's "no proof found as of Nov 2026" is wrong. The scout's Zenodo source (lower bound only) has been deleted, and it was superseded anyway.
- **Recommendation.** Drop this problem as a target. What is left is refereeing Li's proof, or independently building the Lean project. Natural extensions:
  - T_103(a, 2a-d) for d >= 5, using Li's finite-defect framework. Li gives exact defect counts but no enumeration beyond d = 4. These would be new problems, not Propp's.
  - Problems 14–18 (T_113, 2-adic) and Problem 1, which are still open.
- **Method to reuse.** Li's "owner-energy rigidity → non-intersecting ballot paths" technique applies to peripheral diagonals (b/a → 2), where the tilings are nearly frozen. Abacus and compression handle cases with a forbidden bone orientation. BCL's factorization handles the T_112 central diagonals.
