# Verification report V1: binary-determinant-spectrum (0-1 order 11 = ±1 order 12, T = 739)

Verifier: V1 (adversarial). Date: 2026-12-01.
Inputs audited: `statement.md`, `lit_check.md`, `compute/report.md`, `compute/src/gram.c`, `compute/src/decomp.c`, `compute/conj.py`, `compute/analyze.py`, `compute/sat_decomp.py`, `compute/run_all.sh`, `compute/pat.sh`, the logs and outputs under `compute/out` and `compute/logs`, and the archived Orrick–Solomon pages.

## Verdict: CORRECT (computer-assisted; no error found)

I could not find a mathematical error, a code path that prunes more than the argument allows, or a gap in the run coverage. The claim is computer-assisted, so its soundness depends on `gram.c` and on the two decomposition checkers. I audited them line by line and re-ran the key steps independently (see "Independent re-checks"). The residual risks are listed at the end. None of them is a known gap.

## Statement fidelity: MATCHES

- **The problem.** Paseman, MO answer 358430, asks for the set of integer values of det over n×n binary (0-1) matrices. It is open for n = 11, with the note that "the index n shifts by one sometimes, so it may be reported as 12". The claim is about 0-1 order 11, so it matches.
- **Index shift (Lemma 0).** Take R = [[1, 1^T],[1, J−2B]]. Subtracting row 1 from rows 2..12 gives [[1,1^T],[0,−2B]], so det R = (−2)^11 det B. Conversely, any ±1 matrix R of order 12 can be normalised by row and column negations so that its first row and column are +1. This changes only the sign of det, and then B = (J−R')/2 is a 0-1 matrix. Hence {|det B|} = {|det R|/2^11}. This is exactly the Orrick–Solomon definition of the n = 12 spectrum, which the archived spectrum.html defines as "|det R_n|/2^(n−1)".
- **Signed vs absolute values.** For 11×11 matrices, swapping two rows negates the determinant and keeps the matrix 0-1. So the set of signed values is S ∪ (−S), and determining S = {|det|} is equivalent to the problem as asked.
- **Conjectured list.** I fetched the archived spectrum12.html (web.archive.org snapshot 20200117114205, "Page created 3 August 2009"). Its list is identical, token by token, to `conj.py` SPEC: [0,738] [740,765] [767,769] [771,774] [776,777] [779,780] [783,786] [788,789] [792,793] 795 [797,798] [800,801] 805 807 810 816 [818,819] 825 [832,833] 837 840 848 864 873 882 891 896 945 972 1024 1053 1215 1458. `conj.py` gives 812 values including 0, i.e. 811 positive values, and 647 gap values in [739,1457]. The total 2·811+1 = 1623 matches the OEIS A089472 lower bound. I also confirmed that spectrum.html says the spectrum is "known up to size n=11 and for n=13", so n = 12 (±1) was open, as the problem states.
- **Range covered.** v ≥ 739 is handled by the enumeration. v > 1458 is impossible by Hadamard's bound (12^6/2^11 = 1458). All of [0,738] and the 73 conjectured values ≥ 740 have explicit witnesses.

## Lemma-by-lemma findings

**Lemma 0.** Correct (see above).

**Lemma 1 (parity classes).** For u, w ∈ {±1}^12, u·w = 12 − 2d(u,w). Writing wt for the number of −1 entries, d ≡ wt(u)+wt(w) (mod 2).
- Same parity class: d is even, so G_ij ≡ 0 (mod 4). The possible values are {0, ±4, ±8, ±12}, and |G_ij| = 12 means u = ±w, which gives det = 0 < D_T. So excluding ±12 is legitimate.
- Different classes: d is odd, so G_ij ≡ 2 (mod 4). The possible values are {±2, ±6, ±10}; 12 cannot occur.
- No values are missing. In the code, `vals` is built from v = 10 down to −10 with the right residue: same class gives {8,4,0,−4,−8}, cross class gives {10,6,2,−2,−6,−10}. Neither has an off-by-one.
- Negating a row maps wt to 12 − wt, which keeps its parity, so classes are invariant under switching. Since G_ij ≡ 0 (mod 4) holds iff the weight parities agree, G determines the partition.
- a = size of the smaller class ∈ {0..6}, and all seven patterns were run.

**Lemma 2 (symmetry breaking).** This is correct.
- Any partition into classes of sizes a and 12−a can be moved to the pattern p_a by a simultaneous permutation. For a = 6 either class may be called E. After that, the orbit under class-preserving permutations × switchings is finite and stays inside p_a. The key 2|v|+[v>0] is injective on integers, so it is a total order and the lexicographic maximum G* exists. Fixing p_a loses no orbits.
- **(S).** Switching j changes, among columns 1..j, only column j. Inside column j it flips the signs of G_{1j}..G_{j−1,j}; earlier columns involve only indices < j. If the first nonzero entry is negative, flipping it raises its key while leaving the earlier, zero entries alone, so the matrix gets larger.
- **(L).** Take j < k in the same class. The transposition (j k) composed with switching the new position j by ε leaves columns 1..j−1 unchanged (their indices are all < j), and its new column j is ε(G_{1k},…,G_{j−1,k}). So if that vector is lexicographically greater than column j, G* was not maximal. The transposition preserves classes.
- (S) and (L) are each necessary for G*, so G* satisfies both together. No compatibility question arises, because they are necessary conditions on one and the same matrix.
- The code matches this. `coldfs` compares column x = m+1 with every earlier column j ≤ m of the same class at rows t < j (`j <= t continue`), for ε = ±1. It prunes only at the first strict key increase (`k1 > k2`) after an equal prefix. Equality is allowed, and `seen_nz` is reset at the start of each column.

**Lemma 3 (pruning bound).**
1. det G = det G_m · det S, and Hadamard gives det S ≤ ∏ S_ii with S_ii = 12 − b_i^T G_m^{-1} b_i. This is correct, since S is positive definite whenever G is.
2. **Monotonicity.** For a positive definite M and any index subset P, b^T M^{-1} b = max_y (2b^T y − y^T M y). Restricting y to vectors supported on P gives max_{y_P}(2b_P^T y_P − y_P^T M_PP y_P) = b_P^T M_PP^{-1} b_P. So b^T M^{-1} b ≥ b_P^T M_PP^{-1} b_P. **Proved, correct.** (Equivalently, the difference is a quadratic form in the Schur complement and is ≥ 0.) The same fact justifies reusing the level-m factors at level m+1 and the column bound in item 6.
3. Cross-class entries lie in {±2,±6,±10}. If all of them are ±2, then b_P = 2s and q = 4 s^T G_P^{-1} s ≥ 4 min_s s^T adj(G_P) s / det G_P. The Gray code runs over the 2^(p−1) sign vectors with s_0 = +1, which is enough because the form is even in s. The update formula val −= 4 s_k (w_k − A_kk s_k) is correct.
   - I ported the fraction-free Gauss–Jordan (FFGJ) step to Python. On 300 random Gram matrices of p ≤ 11 random ±1 rows of length 12, it agreed exactly with sympy's det and adjugate.
4. Otherwise some cross-class |b_j| ≥ 6, so |b_P|^2 ≥ 4(p−1)+36 = 4p+32. Then q ≥ |b_P|^2/λ_max ≥ (4p+32)/Λ, where Λ is the Gershgorin bound. Correct. The two cases are exhaustive, so taking the min of the two bounds is right.
5. f1 and f2 are floors of nonnegative rationals times 2^20, so L_c ≤ q and 12 − L_c ≥ S_ii, which is a valid upper bound. If F < 0, it is set to 0. That means S_ii ≤ 0, which no positive definite completion allows, so the prune is valid.
   - No ll overflow: min(f1, f2) ≤ f2 ≤ 76·2^20/12, and the min is taken in i128 before the cast.
   - P is the set of placed vertices of the other class, because `forced_same` = (12 mod 4 ≠ 0) = false and `forced_cross` = (14 mod 4 ≠ 0) = true.
6. **Column bound.** det_{m+1} = det_m · (12 − b^T G_m^{-1} b) ≤ det_m · (12 − b_[t]^T G_t^{-1} b_[t]) = det_m · det B_t / det G_t, by item 2 with P = {1..t}. Correct.
   - I re-derived the Bareiss recurrences from Sylvester's identity: dx[t] = (det_t·dx[t−1] − col[t][t−1]^2)/det_{t−1}, and col[t][k] = (det_k·col[t][k−1] − LU[t][k]·col[k][k−1])/det_{k−1} with LU[t][k] = a^{(k−1)}_{t,k}. They match the code, including LU[x][k] = col[k][k−1] by symmetry.
   - dx[t] ≤ 0 is pruned as "not positive definite", which is correct because it is a principal minor.
   - needd uses Fprod(m, m+2) at level m, which is valid by item 2.
   - **Floating point.** All integer inputs are exact in double: det_m ≤ 12^11 < 2^53, Fnum < 2^24, and D_T = (739·2^11)^2 ≈ 2.29e12 < 2^53 (checked at runtime). The product of at most 11 factors carries relative error ≤ ~12·2^−53 ≈ 1.3e−15. The division in needd and the final products add a few ulps. Magnitudes stay below ~1e79, far from overflow and underflow.
   - With the 1e−10 relative margin, a branch whose true bound is ≥ D_T is never pruned. The comparison directions are correct in all three places (node bound, `needd`, column bound).
   - If Fprod(m, m+2) = 0 then needd = inf, but that node has already been pruned at the node level, since Fprod(m, m+1) = 0. For m = N−1 the empty product is 1.

**Lemma 4.** det G = (det R)^2 and 2^11 | det R, so det G must be a perfect square whose root is divisible by 2^11. `output_final` uses `isqrt128` with correction loops, which is exact even though long double = double on arm64.

**Decomposition argument (frames).** Row 1 can be made all +1 by column negations. Columns that agree on the rows fixed so far can be permuted freely without changing those rows. So for any R, inductively permuting columns inside frames to put +1 first in the next row yields a column-permuted R that the search reaches, and RR^T is unchanged. The constraint Σ_f c_i(f)(2x_f − w_f) = G_ik is right, the parity test is correct for negative numbers, and the interval pruning [−sn, sp] discards only infeasible x. Frames stay contiguous. There is no node limit (maxnodes = 0), so NONE is a proof, not an ABORT.

**SAT argument.** Row 0 is all +1, column-lex symmetry breaking is sound by column permutation, and the agreement count is (12+G_ij)/2 via XNOR auxiliaries. The lex encoding is correct. No DRAT proofs were produced.

## Code findings

- **Job splitting.** Every production run used `job=0/1 split=0`. dfs starts at m = 1, so the `m == splitd` branch never fires and no subtree can be skipped. All seven `# done` lines are present (a = 0..6, T = 739). The node counts match the report.
- **Timeouts.** The production runs were not under `to.sh`. The only "Terminated" in the logs is a NOLEX validation run, which is not on the proof path.
- **Reproducibility.** `gram.c` (mtime 01:45) is newer than the stored outputs (01:29–01:33). I rebuilt `gram` from the current source and re-ran all seven patterns at T = 739. The candidate bodies (everything except the timing line) are byte-identical to `out/t12_739_*.txt`.
- **No pruning beyond the argument.** The only `continue` and `return` exits are: (S); (L); dx ≤ 0; the column bound; the node bound; and, in output, the requirements of a perfect square, divisibility by 2^11, and v ≥ T. Each corresponds to a proven condition.
- **No overflow.** FFGJ entries are minors of order ≤ 11 with entries ≤ 112, so products stay below ~1e24, well within i128. Gray-code values are fine as well.
- **State handling across recursion.** Global state (needd, Fnum[m], bcolL[m], colL[m], dxL[m], LU, det_) is indexed per level or saved and restored. Backtracking at level m reads only entries for indices ≤ m, which deeper levels do not overwrite.
- **Production exactness checks.** In production, inexact divisions are not checked; only `-DCHECKADJ` checks them, and that build ran at T = 800. Exactness is a theorem (Sylvester / Bareiss), and `analyze.py` independently recomputes every output determinant exactly. This is acceptable.
- **analyze.py.** It re-verifies every output: residues, positive definiteness, and det = (v·2^11)^2.
- **Non-conjectured candidate set.** From the regenerated files I independently recomputed the set of non-conjectured candidates. It is identical to `out/t12_739.nonconj.txt`: 7,455 lines, 24 values, and SHA-256 cf611f8e… as stated. All 73 conjectured values ≥ 739 occur among the candidates.
- **Decomposition logs.** `out/dec739/*.dec` contains 7,455 NONE (no ABORT, no DECOMP). `out/sat739/*.sat` contains 7,455 UNSAT. Line counts match the chunk inputs.
- **Witnesses.** I wrote my own Fraction-based Gaussian elimination and checked all 812 entries of `witnesses_fill.json`. Every one is an 11×11 0-1 matrix with |det| equal to its key, and the 812 values form exactly my independently typed conjectured set.

## Independent re-checks (V1, scratch code not in repo)

1. **Gram regeneration** from the current source: byte-identical candidate bodies for all seven patterns.
2. **Exact completeness sample.** This used a different generator from `sample_check.py` (greedy best-of-20 ascent) and an **exact** signed-permutation equivalence test by backtracking, not just matching trace invariants. I generated 253 random ±1 matrices R of order 12 with |det R| ≥ 800·2^11, covering 20 distinct values from 800 to 1215. For every one, RR^T was equivalent to an enumerated candidate. There were 0 misses.
3. **Independent SAT check** with a different cardinality encoding (totalizer), my own lex encoding, and a different solver (Glucose4). I ran one randomly chosen candidate for each of the 24 non-conjectured values: 24/24 UNSAT. As a positive control, Grams of signed-permuted witness matrices (v = 740, 819, 972, 1053, 1215, 1458) were 6/6 SAT, and each recovered R was checked.
4. **FFGJ adjugate port** agrees with sympy on 300 random cases.

## Remaining risks (none is a known gap)

1. **One enumerator implementation.** Completeness rests on `gram.c`. I audited it and found it consistent with the proof, and the authors' cross-checks (KEYALT, block patterns, NOLEX, CHECKADJ at T = 800) plus my exact-equivalence sampling all agree. But random sampling cannot reach the non-realizable or rare Gram classes, and no independently written enumerator has reproduced the 7,455-candidate set.
2. **No proof certificates.** UNSAT verdicts have no DRAT proofs. They are backed by two independent complete methods on all 7,455 candidates (frame search and CaDiCaL) and by my Glucose sample on 24 of them, so the risk is low.
3. **Exactness checks in the T = 739 run.** Production does not assert exact divisions. The algebra guarantees them, and CHECKADJ verified them across the whole T = 800 tree.
4. **Write-up gaps.** The report states Lemma 3.2 ("real relaxation") without proof. The proof is supplied above and should be added to any write-up.
