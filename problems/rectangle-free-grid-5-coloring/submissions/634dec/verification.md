# Verification report: rectangle-free 5-colourings (11x36, 11x37, 11x38, 12x36) and corollaries
Verifier: independent verifier agent, 2026-11-27. Code is in `verification_compute/`. It was written from scratch; verify.py and verify2.py were not read.

## Statement fidelity: MATCHES (for what is claimed, which is a PARTIAL answer)
- I fetched FGGP arXiv:1005.3750v2 and read the text.
  - Def 1.2: a rectangle is {(a,b),(a+c1,b),(a+c1,b+c2),(a,b+c2)} with c1,c2 in N, and N here is {1,2,...}. If 0 were allowed, every grid would be non-colourable, so degenerate rectangles are excluded. This is the standard definition (2 distinct rows x 2 distinct columns, any side lengths, not just squares).
  - Def 1.3: containment means n'<=n and m'<=m. No transposes are involved.
  - Def 1.4: OBS_c is the set of grids that are not c-colourable but whose proper subgrids all are.
  - Sec. 9, Open Question 5, verbatim: "Find OBS5 and beyond!"
- My checker uses exactly this notion.
- Settling individual cells is a legitimate partial result toward OBS_5. It does not determine OBS_5: 11x39 and the 16-20 and 26-27 row cells remain open.
- Novelty: I did not re-search the literature. The lit check found no source for the 11- or 12-row cells. Their novelty therefore rests on the lit check alone (confidence medium).

## Claim 1 (four certificates): CORRECT
`verification_compute/check.py` checks each file with three independent methods:
- brute force over all 2-row x 2-column choices;
- per-colour row-pair bitmask intersections;
- per-colour column-pair intersections.

It also checks that each file contains only the characters 0-4 and has exactly the stated number of rows and columns.

| file | dims | colours | mono rectangles (A/B/C) | (colour,row-pair) slots used |
|---|---|---|---|---|
| grid_11x36 | 11x36 | 0-4 | 0/0/0 | 259/275 |
| grid_11x37 | 11x37 | 0-4 | 0/0/0 | 263/275 |
| grid_11x38 | 11x38 | 0-4 | 0/0/0 | 271/275 (matches report) |
| grid_12x36 | 12x36 | 0-4 | 0/0/0 | 324/330 (matches report) |

## Claim 2 (fidelity): CORRECT (see above)

## Claim 3 (corollaries)
`verification_compute/counting.py` computes the **exact integer optimum** by DP. It maximises sum d_j subject to sum C(d_j,2) <= C(n,2) with 0<=d_j<=n, which allows d=0,1,4,... and so does not rely on the "2s and 3s" heuristic. It also computes the joint pair-count bound m*mu(n) > 5*C(n,2).

**(a) 12x37 is not 5-colourable: CORRECT.**
- Per-colour optimum is 88. Your hand derivation (37 + 2k <= 66 gives k <= 14, so 74 + 14 = 88) agrees with the DP. Then 5*88 = 440 < 444.
- Independent second argument: every column splits 12 rows into 5 colours with at least 3+3+1+1+1 = 9 mono row-pairs, so 37*9 = 333 > 330.
- The argument is valid because, for each colour, a row pair can be monochromatic in at most one column.

**(b) 13x36 is not 5-colourable: CORRECT.**
- Per-colour optimum is 93 (36 + 2k <= 78 gives k = 21, so 72 + 21 = 93). Then 5*93 = 465 < 468.
- Joint bound: mu(13) = 3+3+3+1+1 = 11, and 36*11 = 396 > 390.
- The lit-check claim that 13-15 rows have max width 35 is consistent: 13x35 is not excluded (455 = 455; 385 <= 390).

**(c) G_{12,37} and G_{13,36} are in OBS_5: CORRECT, now fully certified, but the certificate was missing from the repo before this check.**
- Colourability is hereditary, so only the two maximal proper subgrids of each need checking.
  - G_{12,37}: needs 11x37 (repo certificate, verified) and 12x36 (repo certificate, verified). **Fully certified.**
  - G_{13,36}: needs 12x36 (verified) and 13x35. **No 13x35 or 15x35 certificate existed anywhere in the repo.** The lit check's /tmp/rf5/own/kts15.py is gone (/tmp/rf5 does not exist). As the repo stood, this corollary was **conditional** on an unarchived lit-checker construction.
- I closed the gap. `verification_compute/kts_15x35.py` does the following:
  - builds PG(3,2) (15 points, 35 lines) and finds a packing into 7 disjoint spreads, i.e. a KTS(15);
  - uses 35 columns, one for each (spread, copy c = 0..4); in column (s,c), the points of the i-th line of s get colour (i+c) mod 5;
  - this works because each line occurs in exactly one spread and so gets 5 distinct colours across its 5 copies. For each colour, the 35 lines carrying it are therefore distinct, and two distinct lines share at most 1 point.
- Checked result: **15x35 has 0 rectangles and 13x35 has 0** (`verification_compute/grid_15x35.txt`, `grid_13x35.txt`). **Archive grid_13x35.txt into compute/solutions/.**
- Transposes G_{37,12} and G_{36,13} are also in OBS_5 (FGGP note after Thm 1.5).

**Other frontier claims checked:**
- 11x40 is excluded (5*87 = 435 < 440; also 280 > 275). So row 11 has max width 38 or 39: correct.
- 11x39 is not excluded by these counting bounds (per-colour optimum 86, and 430 >= 429; 273 <= 275), consistent with the report. Row 12 is exact at 36: correct.

## Claim 4 (12x36 symmetry): CORRECT
`verification_compute/sym12.py` was written independently of the repo script.
- The stored grid is invariant under g: (i,12b+t) -> (i+1 mod 12, 12b+(t+1 mod 12)) with colours mapped by sigma = (0 1 2 3)(4).
- Iterating g from row 0 = 310242343100144121103433130241420220 regenerates all 12 rows exactly.
- Every column has colour counts (3,3,2,2,2). The rows I printed (the first three) have (8,7,7,7,7). Since g maps rows onto each other and permutes columns, all rows have these counts.
- The repo's construct_12x36.py also prints True.

## Issues found
1. compute/report.md says "known 13x35" for the G_{13,36} in OBS_5 claim, but the repo contained no 13x35 certificate. The only construction was in a deleted /tmp directory. GAP (now repaired by verification_compute/grid_13x35.txt; it should be copied to compute/solutions/).
2. construct_12x36.py has a muddled docstring ("determined by row 0... no:"). The code is correct. MINOR.
3. Novelty of the 11- and 12-row results was not independently re-searched (the lit check had an exhausted WebSearch budget). MINOR / caveat.

## Verdict: CORRECT
Per claim: (1) CORRECT, (2) CORRECT, (3a) CORRECT, (3b) CORRECT, (3c) CORRECT given my added 13x35 certificate (it was a GAP in the repo as it stood), (4) CORRECT.

## Confidence
High. The certificates are finite objects checked three ways. The counting bounds were done by exact DP plus a second, independent pair-count argument. The source definition was read from the fetched FGGP PDF.
