# Verification report: attempt 01 (polynomial method), Theorem A

Verifier code: `verification_compute/poly/` (vcoef.c, vdriver.py, expand.py, run outputs `small_direct_vs_grid.out`, `runall.out`, `run12.out`) and `verification_compute/brute/` (brute.c, runbrute.sh, brute.out). None of the attempt's code was reused.

## Statement fidelity: PARTIAL (proves a special case, and says so honestly)
Kourovka 21.130 covers every finite abelian group G of odd order. Theorem A covers subsets of fields with char ≠ 2 and |A| = n with 3 ≤ n ≤ 12. Inside the problem's scope this means G elementary abelian (Z_p^k = (F_{p^k},+), p odd) and |A| ≤ 12. Groups such as Z_9, Z_27, Z_3×Z_9, Z_15 and Z_21 are not covered. Z_15 and Z_21 are not elementary abelian, and their additive groups are not those of fields. The attempt states all of this explicitly in its Summary, in "What was actually proved" and in "Not proved". The label "PARTIAL" is accurate. The extra claims ("any F_p-vector space", torsion-free groups via an embedding Z^d ↪ R) are correct and minor.

## Step checks
- **Translation WLOG.** a ↦ a+g sends every adjacent sum to sum+2g, which is a bijection of G in any abelian group. Distinctness is preserved, and char ≠ 2 is not even needed here. Correct.
- **Pinning x_1 = 0 at position 1.** Rotating the cycle does not change the multiset of adjacent sums, so we may start the cycle at 0. Correct.
- **Observation 1.** s_{i+1} − s_i = x_{i+2} − x_i, which is nonzero when the x's are distinct and n ≥ 3. Every unordered pair of cyclic positions is either adjacent (j − i ≡ ±1 mod n) or in NA. For n = 3, NA is empty. For n = 4, NA = {(1,3),(2,4)}. My independently written factor list (`vdriver.factors`) uses exactly this convention, and it reproduces their numbers.
- **Degree.** C(n−1,2) + n(n−3)/2 = n² − 3n + 1 = (n−1)(n−2) − 1. The monomial ∏y^{n−2}/y_m has the same degree, with exponents ≤ n−2 < n−1 = |A∖{0}| (and n−3 on y_m). For the unpinned P' the degree is n(n−2), the exponents are ≤ n−1 < n = |A|, and the rows used (n = 6, 8, 10, 12) sum to n(n−2). My driver asserts deg = Σt for every row. Correct.
- **Applying the Combinatorial Nullstellensatz (Alon 1999, Thm 1.2).** Q is homogeneous with integer coefficients, and its coefficient in F is the image of the integer coefficient. If Q(y) ≠ 0 at a point of (A∖{0})^{n−1}, then V ≠ 0, so y is a bijection onto A∖{0}. The NA factors then make the non-adjacent sums distinct, and Observation 1 handles the adjacent ones. Correct. The unpinned version with S_i = A is analogous. Correct.
- **Coefficient formula (Lasoń / Karasev–Petrov) and the CRT bound.** The proof in §0 is correct. For integer grids |φ'| ≥ 1, so |coef| ≤ #grid · max|F| is a rigorous bound. My driver uses the same type of bound with its own grids and asserts that the CRT modulus exceeds 2·bound.
- **Covering every odd characteristic, per n** (factorizations checked with sympy):
  - n = 4: 4. n = 5: 32.
  - n = 6: 520 = 2³·5·13 and 476 = 2²·7·17, which are coprime in their odd parts.
  - n = 7: 17042 = 2·8521 (8521 prime) and 16756 = 2²·59·71.
  - n = 8: 2³·3²·7²·313 and 2³·17·59·283.
  - n = 9: 2⁴·8573561 and 2²·57276053 (both odd parts prime and distinct).
  - n = 10: 2²·3²·19²·67·73·487 and 571397289503 (prime).
  - n = 11: 2·17·31·193²·282679 and 2²·19·759757201937.
  - n = 12: the two cyc0 rows share only the prime 11, and the cyc row is ≡ 3 (mod 11).
  - Characteristic 0 is covered by any nonzero row.
  - Every case is covered.

## Independent recomputation (task b)
- **Method 1 (fully independent of the coefficient formula).** Direct exact expansion of the product of linear forms in `expand.py`, pruned to exponents ≤ target. This covers all cyc0 deficit monomials for n = 4..7 and the n = 6 cyc row. It agrees exactly with the attempt: n = 4: ±4, 0; n = 5: ±32, ±24; n = 6: ±520, ±730, 0; n = 7: ±17042, ±36058, ±16756; n = 6 cyc row (5,5,4,2,5,3): 476.
- **Method 2.** My own C implementation of the coefficient formula (`vcoef.c`). It uses incremental products and a DFS, and it runs on random integer grids C_i ⊆ S, where S is a random set of m integers in [−m−3, m+3]. This is a different grid from the attempt's {0..t_i}. The computation is done modulo random 62-bit primes, with exact values recovered by CRT under a rigorous bound. Method 2 agreed with Method 1 on every n ≤ 7 case.
  - cyc0, all deficit monomials, n = 8, 9, 10, 11: every value matches `res_cyc0_{8..11}.json` exactly, signs included.
  - cyc0, n = 12, the two certificate rows: −2675124111304469 = −11²·51001·433490789 and −381117960294483071 = −11·19·1021·1786024398139. Both match.
  - cyc rows: n = 8 gives 2270792 and n = 10 gives 571397289503. Both match.
  - cyc n = 12, t = (11×10, 9, 1). The attempt never computed its exact value. **The exact value is −190765329572954914 = −2·23·487·32411·262736387, which is ≡ 3 (mod 11).** This matches the attempt's GF(121) result of 3, which was the one link the attempt had not cross-checked.
- **gcds.** For each n, the gcd of the certificate coefficients used is a power of 2, except n = 12, where the cyc0 rows have gcd 11 and the cyc row is ≢ 0 (mod 11). No odd prime divides all certificates for any n in 4..12.

## Brute-force sanity check (task c)
`brute.c` pins 0 ∈ A by translation and runs a DFS over Hamilton cycles with a sum bitmask. It flags Z_2² (n = 4) as bad, which is the correct control.
- Fully exhaustive with 0 bad sets: Z_3² for n = 3..9; Z_5, Z_7, Z_11, Z_13 for all n ≤ min(p, 12); Z_5² for n = 3..12 (up to 2.5M subsets at n = 12); Z_3³ for n = 3..12 (7.7M subsets at n = 12); Z_7² for n = 3..6; Z_17, Z_19, Z_23 for n = 3..9.
- No counterexample to Theorem A was found.

## Issues found
1. **"Fully certified" claim before this check** (attempt, "What was actually proved" item 1). The n = 12 characteristic-11 case rested on a single implementation (`coeffgf.c`). GAP in their write-up only, now closed: I computed the exact integer independently, and it is ≡ 3 (mod 11). Severity: MINOR (resolved).
2. **Unneeded condition in the translation WLOG.** The text implies the WLOG step involves char ≠ 2. The translation step works in every characteristic. Odd order is only needed because the certificates are even for n = 4, 5, 6, 8, 9. Severity: MINOR (cosmetic).
3. **Scope.** The result covers elementary abelian groups only. This is acknowledged, but it should not be summarised as "the conjecture for |A| ≤ 12". Severity: MINOR (honestly stated in the attempt).
4. **Unverified side claims.** Lemmas 2–4, Prop. E and Cor. D were not fully re-verified. Theorem A does not depend on them. The antisymmetry of Lemma 4 is consistent with all my computed values. Severity: none for Theorem A.

No FATAL issues and no GAP in the proof of Theorem A.

## Verdict: CORRECT (for Theorem A as stated: fields of char ≠ 2, 3 ≤ n ≤ 12). Relative to Kourovka 21.130 it is a PARTIAL result: elementary abelian groups with |A| ≤ 12.

## Confidence: high
- Every certificate coefficient for n = 4..12 was reproduced exactly by independent code on a different grid. For n ≤ 7 it was also reproduced by direct polynomial expansion, which does not use the coefficient formula at all.
- The only previously single-sourced value (n = 12, mod 11) now has an exact independent value.
- The logical chain (translation, pinning, Observation 1, degree count, the Combinatorial Nullstellensatz) was checked line by line.
- Brute force over several elementary abelian groups found no counterexample.
- Residual risk: both methods share my own reading of the encoding. That encoding is simple, and it was checked against the definitions.
