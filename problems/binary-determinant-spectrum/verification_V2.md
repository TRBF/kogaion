# Verification report V2: binary-determinant-spectrum (0-1 order 11 = ±1 order 12)

Verifier V2, 2026-12-01. I wrote an independent re-implementation. I did not read or run any code under `compute/`. From `compute/report.md` I used only the claimed numbers. The code is in `verification_compute/V2/`.

## Verdict
**CONFIRMED down to T = 739** (the full claimed range).

My own Gram enumerator and my own decomposer give the following:
- The set of values v ≥ 739 attained as |det R|/2^11 by 12×12 ±1 matrices is exactly the 73 Orrick–Solomon conjectured values ≥ 739.
- Every attained value has an explicit witness, checked exactly.
- Every non-conjectured Gram candidate (8,439 of them, 24 distinct values) is not of the form RR^T. This holds under two different row orders.

I also checked the claimed witness data `compute/witnesses_fill.json` (data only) with my own exact determinant. All 812 conjectured values 0..1458 are realised, with 0 mismatches. So the full claimed statement checks out: S_11 equals the conjectured set.

I found **no disagreement** with the claim.
- The candidate value set (97 values), the 24 non-conjectured values, and the number of invariant classes (v, a, tr G^2..tr G^8), **1,155**, all agree exactly with the report.
- The per-a class count for a = 1 (**118**) also agrees with the report.

Caveat: agreement of invariant classes is evidence, not proof, that the two enumerations find the same orbits. My completeness argument below does not depend on the report.

## Statement fidelity
- The problem is the set {|det B| : B ∈ {0,1}^{11×11}}, and the claim is that it equals the conjectured list.
- The reduction used is Lemma 0: |det B| = |det R|/2^11 with R = [[1, 1^T],[1, J−2B]], and every ±1 R normalises to this form. This is standard, and I re-derived it.
- I typed the conjectured list in myself from lit_check.md (`mkconj.py`). It has 811 positive values plus 0, which matches 2·811+1 = 1623 = the OEIS A089472 lower bound.
- Values below 739 are covered by the witness data, which I checked independently.

## Method (different from the report's)

### Enumerator `genum2.c`, production build `-DMINGREEDY`
It enumerates 12×12 integer symmetric positive definite G with:
- diagonal 12;
- a two-class vertex partition, with G_ij ∈ {0,±4,±8} inside a class and {±2,±6,±10} across classes;
- det G ≥ D_T = (T·2^11)^2.

**Class pattern.** a = size of the smaller class. The larger class takes slot 0 and the smaller class takes slots 1, 3, …, 2a−1, in the pattern O E O E … O O. This differs from the report's pattern, which puts E at slots 0, 2, ….

**Symmetry breaking (Lemma B, min-residual greedy order inside each class).**
- At each slot k of class c, the vertex placed is one with *minimal* Schur residual s_y(k) = det G[{0..k−1,y}]/det G[0..k−1] among the remaining class-c vertices.
- Ties are broken by the lexicographically maximal sign-normalised column (G_{0y},…,G_{k−1,y}).
- Then each vertex is switched so that the first nonzero entry above the diagonal in its column is positive.
- Such an order always exists: build it greedily. Switching changes neither residuals nor normalised restricted columns.
- The enforced necessary conditions are, for every later vertex y in slot k's class: det G[{0..k−1,y}] ≥ det G[0..k], and on equality col_y ≤_lex col_k. These are exact integer comparisons.
- This is not the report's lex-max-matrix (S)/(L) canonicity.

**Pruning bound (different from the report's).**
- At stage m, det G = D_m · det(Schur complement on the future set). By Hadamard on that positive definite Schur complement, det G ≤ D_m · ∏_{y≥m} s_y(m).
- For the vertex m being built, s_m(m) ≤ s_m(k) for every prefix k, because residuals are nonincreasing.
- For a future vertex y of class c: s_y(m) ≤ min(12, U_c) with U_c = 12 − 4p/Λ.
  - p = the number of placed vertices of the other class P.
  - Λ ≥ λ_max(G_PP), taken as the minimum of the Gershgorin bound, the Frobenius norm and (tr G_PP^4)^{1/4}, all rounded up.
  - Justification: b^T G_m^{-1} b ≥ b_P^T G_PP^{-1} b_P (maximise 2z^T b − z^T G_m z over z supported on P), which is ≥ |b_P|^2/λ_max, and |b_j| ≥ 2 on P.
- The report instead uses an exact minimum over sign vectors with adjugates. Mine is a weaker, eigenvalue-type relaxation.
- Positive definiteness is checked exactly at every entry (a bordered minor ≤ 0 means prune).

**Arithmetic.**
- Every minor is computed exactly with fraction-free Bareiss on the bordered matrix, using __int128 intermediates. All minors are of positive-definite-checked submatrices, so they are ≤ 12^12 < 2^53, and products are < 2^127.
- The `check=1` build asserts that every Bareiss division is exact and has no overflow, and recomputes every leading minor and every final det by full Bareiss. The check build was run for n = 8, 9, 10, for n = 12 at T = 900 (a = 0, 3, 6), and at T = 739 (a = 1, 2). There were no failures, and the output was identical to production.
- Only the bound comparison is done in double. It compares logs of exactly representable integers (< 2^53), with a pruning margin of 1e-9 in log space. Rounding error is below 1e-12, so pruning is conservative.
- Leaf filter: det G = (v·2^11)^2 exactly, v ≥ T. The leaf also computes tr G^2..tr G^8 exactly.

**Completeness.** Let R be a ±1 matrix with |det R| ≥ 739·2^11. Then G = RR^T is positive definite with diagonal 12. The parity-class congruences hold: u·w = 12 − 2d(u,w) with d ≡ wt u + wt w (mod 2), and |G_ij| = 12 would force det = 0. Relabel G by the Lemma-B order and switching. That matrix satisfies every pruning test, because each test is either a necessary condition or a valid upper bound. So it is output. I also ran the max-residual variant (the default build of the same file) as a second, different symmetry breaking.

### Decomposer `decomp.c`
It decides whether G = RR^T.
- Columns are negated so that row 0 is all +1, then sorted in decreasing lexicographic order. So in each row, inside each block of columns that agree on the earlier rows, the entries are +1s then −1s.
- Rows are therefore given by per-block counts x_f, subject to Σ_f sgn_f(j)(2x_f − w_f) = G_ij. These counts are enumerated with interval pruning.
- This search is complete by the stated normal form.
- Every DECOMP witness is re-verified as RR^T = G by `checkdec.py`.

## Validation (known spectra)
| order (±1) | T | candidate values ≥ T | decomposable values | non-decomposable | expected |
|---|---|---|---|---|---|
| 8 | 19 | 20, 24, 32 | – | – | {20, 24, 32} ✓ |
| 8 | 12 | 12–18, 20, 24, 32 | all of them | – | 0-1 order 7 spectrum ✓ |
| 9 | 41 | 42, 44, 45, 48, 56 | – | – | 0-1 order 8 ✓ |
| 9 | 30 | 30–40, 42, 44, 45, 48, 56 | all of them | – | ✓ |
| 10 | 103 | 104, 105, 108, 110, 112, 116, 117, 120, 125, 128, 132, 144 | all except 132 | 132 (all 25 candidates NONE) | {104,…,128,144}, first gap 103 ✓ |
| 10 | 90 | 90–102, 104, …, 144 (103 absent) | | | ✓ |

The counts of positive values are consistent with A089472: 21, 45 and 113 positive values for 0-1 orders 7, 8 and 9.

At every order above, the min-greedy and max-greedy symmetry breakings give identical invariant-class sets. They also agree at n = 12 for T = 1000 and 900 (all a), and for T = 800 (a = 1..6; I skipped a = 0 because the max-greedy order is slow there). The first version (`genum.c`: global greedy, no class pattern) also agrees at n = 10, T = 103 and n = 12, T = 1000.

Positive control: 200 random large-|det| 12×12 ±1 matrices, randomly signed and permuted, all came back DECOMP with verified witnesses.

## Results, n = 12 (±1 order 12)
Production run at T = 739, min-greedy, 3 processes:

| a | candidates (mine) | candidates (report) | invariant classes | non-conj lines | CPU s |
|---|---|---|---|---|---|
| 0 | 44,388 | 44,534 | 161 | 2,179 | 16.8 |
| 1 | 12,861 | 12,623 | 118 (report: 118) | 726 | 13.1 |
| 2 | 20,806 | 19,941 | 222 | 424 | 29.8 |
| 3 | 37,125 | 25,477 | 194 | 68 | 65.6 |
| 4 | 76,315 | 54,739 | 219 | 2,082 | 112.7 |
| 5 | 109,059 | 92,115 | 139 | 747 | 127.0 |
| 6 | 130,751 | 142,777 | 102 | 2,213 | 115.8 |
| total | 431,305 | 392,206 | **1,155 (report: 1,155)** | 8,439 (report: 7,455) | 481 |

Candidate multiplicities differ from the report's, as expected with different symmetry breaking. The orbit-level quantities agree:
- **97 distinct candidate values ≥ 739** (report: 97).
- All 73 conjectured values ≥ 739 occur.
- **The same 24 non-conjectured values**: 739, 766, 770, 782, 790, 804, 808, 812, 817, 828, 836, 846, 852, 880, 900, 918, 936, 960, 990, 1008, 1080, 1134, 1152, 1296.

Per-value counts of my non-conjectured lines: 739:609, 766:1107, 770:27, 782:379, 790:411, 804:506, 808:663, 812:214, 817:947, 828:1224, 836:88, 846:614, 852:15, 880:54, 900:114, 918:138, 936:375, 960:90, 990:135, 1008:465, 1080:28, 1134:121, 1152:70, 1296:45. Several match the report's counts exactly (e.g. 1008, 1296, 990, 960, 936, 900).

The SHA-256 of my sorted invariant-class list (`out/inv739_classes.txt`) is 44ae1245b7b8a8445c0650aef97452cd71e8f5d37dacd3666c2b991c8f2627b0. It cannot be compared with the report's candidate-file hashes, which depend on the representatives chosen.

Decomposition:
- **All 8,439 non-conjectured candidates: NONE.** No aborts at a cap of 2e10 nodes. Maximum 8.1e7 nodes per candidate, 7.1e9 nodes total, 263 CPU s.
- Repeated with every Gram matrix's vertex order reversed (a different search tree): **8,439 NONE**, 293 CPU s.
- Attainability above the threshold: from 2,796 sampled candidates (≤ 8 per value per a), 72 of the 73 conjectured values ≥ 739 have a verified DECOMP witness. For the remaining value, 816, I decomposed all 1,324 candidates: 450 DECOMP with verified witnesses, for example the R printed in `out/c816.dec`.
- No candidate with a non-conjectured value ever decomposed.

Descent (min-greedy, CPU): T = 1000 under 1 s; T = 900 about 1 s; T = 800: 37 s; T = 739: 481 s, which is 2.6 min wall on 3 processes. The global max-greedy prototype was much slower: T = 800, a = 0 did not finish in 4.5 min, so I abandoned it as the production order.

Witness data: `check_wit.py` (my own exact Fraction determinant) on `compute/witnesses_fill.json` gives 812 witnesses, 0 mismatches, and the covered set equals the conjectured set exactly.

## Issues found
None affecting the claim. Minor points:
1. The report states candidate *counts* as if they were canonical. They depend on the symmetry breaking: mine give 431,305 / 8,439 versus the report's 392,206 / 7,455. Only the value sets and invariant classes are meaningful for comparison. MINOR (presentation).
2. Neither the report's nor my decomposition non-existence verdicts come with a checkable certificate. Mine are two runs of a single complete search algorithm under two row orders; the report's SAT runs have no DRAT. My decomposer is independent code, so the two together give two independent implementations. MINOR.

## Limitations
- One author wrote both the enumerator and the decomposer, though under different design choices from the report's. The bound uses double logs with a proven 1e-9 margin; all minors are exact.
- For a = 0 at n = 12, T = 800, the max-greedy cross-check did not run, because that order is very slow there.
- Lemma B (min-greedy plus lex tie-break) is the key soundness claim. It was checked empirically against the max-greedy order on all small orders and at n = 12 (T ≥ 800), with identical invariant classes.

## Regeneration (from `verification_compute/V2/`)
- `python3 mkconj.py` writes the conjectured and known lists.
- `sh run12.sh 739` builds `genum2min` and runs all a with 3 processes. Output: `out/p_T739_a*.inv` and `.nc`, which combine into `out/p_T739.nc`.
- Decompose: `cc -O2 -o decomp decomp.c`, then `./decomp 12 20000000000 < out/p_T739.nc`, then `python3 checkdec.py`.
- Validation: `sh validate_small.sh` (with TMPDIR set), `python3 posctl.py 12 200 1`, `sh sample_run.sh 739 8 <tmpdir>`, `sh run816.sh`, `sh cross.sh`, and `python3 -I check_wit.py ../../compute/witnesses_fill.json`.
- `.gitignore` excludes binaries and large `.nc` files; every committed file is < 5 MB.
- SHA-256: genum2.c e7e4385a03eacf66df3739a1f28158fe7ca3f514d330c61ace0d33902ae4c536, decomp.c 497552e014d2466dcfe0cd38b3cebaa6d979afedf3a3752726588a19e575ef8a.

## Confidence
High that the claimed result is correct for T = 739, that is, for the full spectrum.
- Two different symmetry-breaking schemes in my code, plus the report's scheme, agree on the invariant-class set.
- The known spectra at orders 8, 9 and 10 are reproduced exactly, including the 132 non-decomposable trap at order 10.
- All arithmetic deciding the result is exact.
