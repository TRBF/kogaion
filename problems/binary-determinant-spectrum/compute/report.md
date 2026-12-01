# Computation report: binary-determinant-spectrum (0-1 order 11 = ±1 order 12)

Round: 2026-12-01, one computation-only round (`computer` subagent), on a laptop (Apple M2, 8 cores, 8 GB).
The subagent was not allowed to write this file, so the orchestrator saved its returned report here verbatim (minor formatting only).
**Status of this result: UNVERIFIED** until the §6 verification is in `../verification.md`.

## What was computed
- Spectrum S = {|det B| : B ∈ {0,1}^{11×11}} = {|det R|/2^11 : R a 12×12 ±1 matrix} (Lemma 0). Conjectured list (lit_check.md) encoded in `conj.py`: 811 positive values plus 0; 647 gap values in [739,1457].
- Main run: all candidate Gram matrices G = RR^T (12×12) with det G ≥ (739·2^11)^2 up to symmetry, then an exhaustive decomposability test of every candidate whose value v = sqrt(det G)/2^11 is non-conjectured.
- Validation on known cases with the same code path: ±1 order 10 (0-1 order 9) T = 103 and 90; ±1 order 8 (0-1 order 7) T = 19 and 12.
- Explicit 11×11 0-1 witnesses for all 812 conjectured values 0..1458.

## Completeness argument (for the adversarial verifier)
**Lemma 0 (reduction).** For B ∈ {0,1}^{11×11}, R = [[1, 1^T],[1, J−2B]] has det R = (−2)^11 det B (subtract row 1 from the others). Conversely every ±1 R can be normalised by row/column negations to first row and column +1, and then B = (J−R')/2. So S = {|det R|/2^11} and 2^11 | det R.

**Lemma 1 (parity classes, n = 12).** For u, w ∈ {±1}^n, n even: u·w = n − 2d(u,w), d(u,w) ≡ wt(u)+wt(w) (mod 2). Same weight-parity class ⇒ G_ij ≡ 0 (mod 4), G_ij ∈ {0, ±4, ±8}; different classes ⇒ G_ij ≡ 2 (mod 4), G_ij ∈ {±2, ±6, ±10} (|G_ij| = 12 forces det = 0). The class partition is determined by G (i ~ j iff G_ij ≡ 0 mod 4). Let a = size of the smaller class, 0 ≤ a ≤ 6.

**Lemma 2 (symmetry).** For a signed permutation Q, QR has Gram QGQ^T, the same |det| and the same decomposability. For each a fix pattern p_a (positions 1,3,…,2a−1 class E, the rest O). Take the lexicographically maximal G* in the orbit under class-preserving permutations × switchings D·D, reading the upper triangle column by column (G12; G13, G23; G14, …) with key(v) = 2|v| + [v > 0]. Then
- (S): in each column j, the first nonzero among G*_{1j}..G*_{j−1,j} is positive (else switching j increases the matrix at that position and changes nothing earlier);
- (L): for j < k in the same class and ε = ±1, ε(G*_{1k},…,G*_{j−1,k}) ≤_lex (G*_{1j},…,G*_{j−1,j}) (else swapping j,k and switching by ε leaves columns 1..j−1 unchanged and makes column j larger).

**Lemma 3 (pruning bound, exact).** G positive definite, diagonal 12, G_m its leading m×m block, F = {m+1..12}.
1. det G = det G_m · det S (Schur complement S, positive definite); Hadamard: det S ≤ ∏ S_ii, S_ii = 12 − b_i^T G_m^{-1} b_i.
2. For a future vertex i of class c, with P the placed vertices of the other class, minimising over the other coordinates (real relaxation): b^T G_m^{-1} b ≥ b_P^T G[P,P]^{-1} b_P.
3. If all |b_j| = 2 this is ≥ 4·min_{s∈{±1}^p} s^T G_P^{-1} s, computed exactly (adjugate via fraction-free Gauss–Jordan, Gray-code search).
4. Otherwise |b_P|^2 ≥ 4p+32 and the form is ≥ (4p+32)/Λ, Λ = Gershgorin bound on λ_max(G_P).
5. S_ii ≤ 12 − L_c, L_c the smaller bound floored to a multiple of 2^-20; det G ≤ det G_m ∏_{i∈F}(12 − L_{c_i}).
6. Column-wise: while choosing the next column b entry by entry, det G_{m+1} ≤ det G_m · det(B_t)/det(G_t), B_t the principal submatrix on {1..t, x}; det B_t ≤ 0 ⇒ not positive definite. Factors from G_m stay valid for completions (monotone relaxation).

Numerics: all determinants and minors are exact (fraction-free Bareiss in __int128; positive-definite minors ≤ 12^12, no overflow). Only the final comparison of (det · ∏ factor numerators) with D_T·2^{20r} is in double precision, with exactly representable integer inputs and relative error < 2·10^-14; a branch is pruned only if lhs < rhs·(1 − 10^-10).

**Lemma 4.** det G = (det R)^2 and 2^11 | det R, so the filter det G = (v·2^11)^2, v ≥ T is necessary.

**Enumeration claim.** `gram.c` branches over every allowed value of every entry, column by column, and discards a partial matrix only if it violates (S)/(L), is not positive definite (some det B_t ≤ 0), or its Lemma-3 bound is < D_T. Hence for every 12×12 ±1 R with |det R| ≥ 739·2^11, some H-equivalent copy of RR^T is output.

**Decomposition.** Every non-conjectured output was shown not to be RR^T for any ±1 R, in two independent ways:
- Frame search (`src/decomp.c`): row 1 fixed to all +1; rows added one at a time; within each frame (columns identical on the fixed rows) +1 entries are placed first (column permutations inside a frame preserve the fixed rows and RR^T); all integer frame-count vectors x with Σ_f c_i(f)(2x_f − w_f) = G_ik are enumerated; only constraint-violating vectors are pruned.
- SAT (`sat_decomp.py`, separate code): variables = entries of R, agreement counts by cardinality constraints, symmetry breaking row 1 all +1 and columns lex-ordered; CaDiCaL 1.5.3 via python-sat.
Decomposability is H-invariant, so no non-conjectured value in [739,1458] is attained.

## Method + files (under `compute/`)
- `src/gram.c` (enumerator; `gram n T pattern job njobs split outfile`; variants `-DCHECKADJ`, `-DNOLEX`, `-DKEYALT`), `src/decomp.c` (frame decomposer), `pat.sh`/`pat2.sh` (patterns), `to.sh` (perl timeout), `run_all.sh [T]` (full pipeline, exact commands).
- `analyze.py` (independent exact recheck of every candidate: symmetry, residues, positive definiteness, det = (v·2^11)^2; value tally), `sat_decomp.py`, `sample_check.py`, `inv_compare.py`, `decomp_posctl.py`.
- `witnesses.py`, `witness_fill.py`, `check_witnesses.py` (standalone, imports nothing local, sympy Berkowitz determinant).
- Outputs: `results_T739.json`; `witnesses_ge739.json` (67 values), `witnesses_fill.json` (all 812 conjectured values with explicit B); `out/t12_739.nonconj.txt(.gz)` — 7,455 non-conjectured candidates, SHA-256 of uncompressed file cf611f8e843496195accdf84373276e91f851236b03bd85ae3ee0ec2422df496; `out/t12_739.summary.json`; `out/dec739/*.dec`, `out/sat739/*.sat`; `logs/`.
- Large files (raw candidates, 392,206 lines ≈ 60 MB, and validation outputs) are in `compute/.gitignore`; regenerate with `sh run_all.sh 739`. SHA-256 of the full candidate list in generation order: 1a71277029ad3fd76640031235ab51b1ba520969c8c0b7aaac56792b77d98e48. Regeneration with the final binary reproduced all 7 pattern files byte-for-byte.

## Results
Gram enumeration, T = 739 (≈57 s wall, patterns in parallel):

| a | finals | candidates | column nodes | CPU s |
|---|---|---|---|---|
| 0 | 2,219,239 | 44,534 | 1.30e8 | 45.5 |
| 1 | 1,390,122 | 12,623 | 8.3e7 | 20.6 |
| 2 | 2,353,573 | 19,941 | 1.58e8 | 27.7 |
| 3 | 3,103,026 | 25,477 | 2.44e8 | 31.0 |
| 4 | 5,023,971 | 54,739 | 3.61e8 | 37.7 |
| 5 | 7,967,756 | 92,115 | 4.40e8 | 45.5 |
| 6 | 10,810,941 | 142,777 | 4.66e8 | 56.8 |

Descent: T = 1000: 0.3 s CPU, 733 candidates; T = 900: 2.2 s; T = 800: 28 s.

97 distinct values v ≥ 739 among candidates; all 73 conjectured values ≥ 739 re-found (sanity check passes); 24 non-conjectured values occur (candidates): 739 (442), 766 (819), 770 (27), 782 (407), 790 (262), 804 (494), 808 (561), 812 (146), 817 (976), 828 (1127), 836 (54), 846 (521), 852 (9), 880 (54), 900 (114), 918 (113), 936 (375), 960 (90), 990 (135), 1008 (465), 1080 (28), 1134 (121), 1152 (70), 1296 (45) — 7,455 total.

Decomposition of the 7,455: frame search 7,455 NONE (1.35e10 nodes total, max 1.6e8 per candidate, 32 s wall on 6 processes); SAT 7,455 UNSAT (max 9.8 s per instance, 1,925 s wall on 5 processes).

Witnesses: `check_witnesses.py` confirms 812 values, 0 mismatches; compressed, exactly the conjectured list [0,738] [740,765] [767,769] … 1458. The random walk (≈4 million steps) never reached a non-conjectured value.

Validation:
1. ±1 order 10 (0-1 order 9). T = 103: candidate values {104,105,108,110,112,116,117,120,125,128,132,144}; the 50 candidates with v = 132 (25 distinct) are all NONE (frame) and the 25 distinct UNSAT (SAT); every other value decomposes — exactly the known spectrum above 103. T = 90: decomposable values exactly 90–102, 104, 105, 108, 110, 112, 116, 117, 120, 125, 128, 144; 132 does not decompose; 103 never appears. SAT and frame search agree on all 225 n = 10 instances.
2. ±1 order 8: T = 19 candidate values {20, 24, 32}; T = 12 all candidate values in the known spectrum.
3. `-DCHECKADJ` build, T = 800, all patterns: every completed column's determinant recomputed by full Bareiss; adjugate identity, exactness of divisions and the Gray-code minimum (vs brute force) asserted; no failure; output identical to production.
4. Alternative symmetry breaking: KEYALT at T = 739: 394,530 candidates, same 97 values, same 1,155 invariant classes (v, a, tr G^2..tr G^8) as production. Block pattern O^11 E, a = 1, T = 739: 869,168 candidates, same 118 invariant classes. NOLEX (switching only): a = 0 at T = 1100 identical invariant sets; a ≥ 1 at T = 1000 identical value sets.
5. 3,000 random 12×12 ±1 matrices with |det| ≥ 739·2^11 (72 values): all Gram invariants present among candidates.
6. Decomposer positive control: 300 random signed-permuted Gram matrices, all DECOMP.

## Surprises / conjectures suggested by data
- At even order the parity classes force |G_ij| ≥ 2 between classes, giving strong exact pruning; the Gram method is easy here (only 1,155 invariant candidate classes at T = 739), contrary to the lit_check estimate.
- Gram candidates with determinant of the right form exist for 24 gap values (e.g. 739, 1008, 1296), none decomposable — analogous to v = 132 at n = 10.

## Candidate counterexamples
None. No non-conjectured value is attained.

## Limitations
- Single Gram-enumerator implementation; soundness rests on the argument above and the validations; no independently written enumerator yet.
- Symmetry breaking uses necessary conditions only (heavy duplication; efficiency, not soundness).
- SAT verdicts without DRAT proofs.
- Budget respected (a few minutes with a 7th short-lived process).
- Suggested independent verification: re-implement the Gram enumeration (e.g. Python at T ≥ 900, or a different bound), compare with the nonconj hash, re-run SAT with DRAT via tools/cadical + drat-trim.

## Regeneration
`cd compute && sh run_all.sh 739` (builds binaries, regenerates all gitignored outputs).
