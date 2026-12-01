# Verification report V3: binary-determinant-spectrum (2026-12-01)

Verifier V3 was asked to assume the claim is wrong. All code below is my own. I did not import or run anything under `compute/`; I only read its data files (`witnesses_*.json`, `out/t12_739.nonconj.txt`, `out/t12_739.conj.txt`, `out/t10_v132.txt`) and `report.md`.
Code, logs and the `.gitignore` are in `verification_compute/V3/`.

## Statement fidelity: PARTIAL
The checked claim is: |det| spectrum of 11x11 (0,1)-matrices = Orrick–Solomon conjectured list.
- I parsed the conjectured list myself from `lit_check.md` and cross-checked it against the archived source `http://www.indiana.edu/~maxdet/spectrum12.html` (Wayback capture of 2020-01-17, saved as `V3/spectrum12.html`). It matches interval by interval. The list has 811 positive values plus 0, maximum 1458, and 647 gap values in [739,1457].
- Part A (witnesses) and Part B (non-decomposition of the listed candidates) together give the full result only if the Gram enumeration (`gram.c`) is complete. **I did not check that.** Part B covers only the 7,455 candidates in the file.

## Part A (lower bound, witnesses): CONFIRMED
`V3/partA.py` does the following:
- Determinant: exact `Fraction` Gaussian elimination with pivoting (not Bareiss, not sympy). Each determinant is also checked modulo the primes 1000003 and 998244353 with a separate modular elimination.
- `witnesses_fill.json`: 812 entries. Every matrix is 11x11 with entries in {0,1}, and |det| equals the claimed key in every case (0 mismatches). The set of keys is exactly the conjectured set (no values missing, no extra values).
- `witnesses_ge739.json`: 67 entries, 0 mismatches, all of them conjectured values. This is a subset of the 73 conjectured values ≥ 739; the 6 not in it are covered by `witnesses_fill.json`.
- Sign: swapping two rows of B negates det, so the signed spectrum is ±S, giving 2·811+1 = 1623 values. This matches the OEIS A089472 lower bound.

## Part B (non-decomposition of the 7,455 candidates): CONFIRMED (for the file's candidates)
### B1. Integrity and exact recheck (`V3/partB1.py`)
- SHA-256 of `t12_739.nonconj.txt` is cf611f8e…df496, as claimed. The `.gz` decompresses to the same hash.
- Format: `v` followed by 66 upper-triangle entries in column order (G12; G13, G23; …). All 7,455 lines have 67 fields.
- I rechecked every G exactly. Each one has: symmetry; diagonal 12; even entries with |G_ij| ≤ 10; the two-class parity structure (i~j iff G_ij ≡ 0 mod 4, and the relation is consistent with a partition into at most 2 classes); positive pivots in a Fraction LDL^T, so G is positive definite; det G = (v·2^11)^2 exactly; and v ∉ conjectured list, 739 ≤ v ≤ 1457. **0 failures.**
- Per-v candidate counts match `report.md` exactly: 739:442, 766:819, 770:27, 782:407, 790:262, 804:494, 808:561, 812:146, 817:976, 828:1127, 836:54, 846:521, 852:9, 880:54, 900:114, 918:113, 936:375, 960:90, 990:135, 1008:465, 1080:28, 1134:121, 1152:70, 1296:45 (total 7,455).

### B2. Equivalence classes under simultaneous signed permutation
- Method: nauty's `dreadnaut`, which I built myself from `tools/nauty2_8_9` sources into `V3/`. Each G becomes a doubled graph on 24 vertices i±. Every vertex pair gets a subdivision vertex colored by its entry: G_ij for same-sign pairs, −G_ij for opposite-sign pairs, and a special color for the pair {i+, i−}.
- From nauty's canonical labelling I build C = Q G Q^T explicitly for a signed permutation Q, and classes are grouped by C. The grouping is self-certifying: equal C means the matrices are explicitly signed-permutation equivalent, whether or not nauty is correct. Nauty only matters for how small the number of classes is.
- Result: **49 distinct classes**. Per v: 739:1, 766:2, 770:1, 782:1, 790:1, 804:3, 808:2, 812:1, 817:1, 828:11, 836:1, 846:5, 852:1, 880:1, 900:2, 918:5, 936:1, 960:1, 990:1, 1008:2, 1080:1, 1134:2, 1152:1, 1296:1.
- These counts are much smaller than the "1,155 invariant classes" in the report, but that figure covers all candidates, including conjectured values, so there is no conflict. The enumeration's duplication is heavy (for example, 442 candidates for v = 739 form a single class).

### B3. Independent SAT encoding (`V3/enc.py`)
- Variables: x_ik ⇔ R_ik = +1.
- For each i<j and column k, an agreement variable a_ijk ⇔ (x_ik ⇔ x_jk) is defined by 4 clauses.
- "Exactly (G_ij+12)/2 agreements" is encoded with a hand-written Sinz sequential counter: ≤ k on the a's and ≤ 12−k on their negations. I brute-force tested it for all m ≤ 7, all k, and all assignments: 0 errors.
- Symmetry breaking (sound): RR^T is invariant under R → R·D·P, where D is a column negation and P a column permutation. Given any solution, first negate columns so row 0 is all +1, then sort columns into non-increasing lex order (row 0 most significant, +1 > −1); row 0 stays all +1.
  - So WLOG row 0 is all +1 and adjacent columns are lex-non-increasing.
  - The lex constraint uses "equal-so-far" auxiliaries that are forced only in the implied direction. This only adds constraints that the sorted solution satisfies.
  - No row symmetries are used, since G is fixed.
- Size: 10,561 variables, about 22.5k clauses per instance.

### B4. Solving with DRAT checking
- Tools: `tools/cadical/build/cadical` (version 3.1.0, default options, binary DRAT) and `tools/drat-trim/drat-trim`. `V3/runsat.py` is resumable and deletes proofs after checking.
- (i) **49 class representatives** (canonical C): 49/49 UNSAT, all `s VERIFIED`. Solve time total 80 s, max 3.4 s. drat-trim total 61 s, max 2.7 s. Proofs total 0.24 GB, max 8.0 MB. Log: `V3/sat_reps.log.jsonl`.
- (ii) Redundancy run: **all 7,455 original candidates as given in the file** (no canonicalisation, random order): 7,455/7,455 UNSAT, all `s VERIFIED`.
  - Solve time total 8,073 s, max 8.1 s. drat-trim total 6,296 s, max 7.4 s. Proofs total 24.5 GB (streamed and deleted), max 21 MB.
  - Per-v verified counts equal the file's per-v counts.
  - 0 SAT, 0 timeouts, 0 drat-trim failures. Wall time about 80 min on 3 processes. Log: `V3/sat_all.log.jsonl`.

### B5. Controls
- **Random positive control** (`V3/posctl.py`): 600 random R, with rows signed-permuted, G = RR^T. Result: 600/600 SAT. Each model was checked against every clause, R was extracted, and RR^T = G was checked exactly.
- **Positive control from the same enumerator** (`V3/controls.py`): for each of the 73 conjectured values v ≥ 739, I drew random candidates from `t12_739.conj.txt` until one was SAT. Result: 73/73 values decompose. Each R was checked exactly: RR^T = G and |det R| = v·2^11. This is also a weak sanity check of the enumeration: it does produce decomposable Grams for every conjectured value ≥ 739.
- **Negative control**: the 25 n = 10 candidates with v = 132 (a known gap of 0-1 order 9) are all UNSAT and DRAT `s VERIFIED` with my encoding at n = 10.

## Issues found
1. **Completeness of the Gram enumeration is not verified here** (out of scope for V3). Lemmas 2 and 3 and `gram.c`'s pruning carry the whole upper bound. Until it is checked independently, the overall theorem stays at the authors' own evidence level. Severity for the overall claim: GAP (not checked by V3); it does not affect Parts A and B.
2. **Tooling bug: `tools/cadical/build/cadical` 3.1.0 prints invalid models in its default configuration.**
   - The `v` lines are incomplete and contain wrong variable indices; I reproduced this on random satisfiable instances. In about 2–4% of SAT runs the printed model violates the CNF. This happens with default options and also with `--congruence=false`. It does not happen with `--plain` or with kissat.
   - The SAT/UNSAT exit codes were always correct in my runs, and every UNSAT here is DRAT-certified, so the Part B conclusion is unaffected.
   - Any agent in this repo that extracts SAT witnesses from this binary without checking the model is at risk. Use `--plain` or kissat, or always check the model against the clauses.
   - Severity for this claim: MINOR (tooling).
3. `witnesses_ge739.json` covers only 67 of the 73 conjectured values ≥ 739, not all of them. `witnesses_fill.json` covers all 812 values, so this has no effect. Severity: MINOR.
4. The authors' SAT run had no DRAT proofs, as their own limitations section says. V3 closes this gap for the 7,455 listed candidates.

## Verdicts
- **Part A: CONFIRMED.** All 812 conjectured values (0..1458) are realised by explicit, exactly checked 11x11 0-1 matrices.
- **Part B: CONFIRMED.** None of the 7,455 candidates in `t12_739.nonconj.txt` (49 signed-permutation classes) is RR^T for a 12x12 ±1 matrix R. All 7,455 originals and the 49 representatives are UNSAT with drat-trim-verified DRAT proofs, using an independent encoding whose symmetry breaking is justified above.
- **Limitation:** Part B only covers the candidates in the file. Whether every ±1 R with |det R| ≥ 739·2^11 has an equivalent Gram in the enumerator's output (enumeration completeness) is a separate question that V3 did not address. Without it, the full theorem "spectrum = conjectured list" is not established by V3.

## Confidence
- High for Parts A and B as scoped: exact arithmetic, an independent encoding, DRAT certificates for every instance, and positive and negative controls pass.
- The only trusted components are drat-trim, the Python Fraction arithmetic, and the written soundness argument for the column symmetry breaking.

## Regeneration
From `verification_compute/V3/`:
- `python partA.py <problem_dir>`
- `python partB1.py <problem_dir>` (needs `./dreadnaut`; the build command is in `.gitignore`)
- `python runsat.py reps.jsonl sat_reps.log.jsonl 3`
- To rebuild `all_orig.jsonl`, parse `t12_739.nonconj.txt` into `{cid: line index, v, members: [idx], G}`. For `all_orig_shuf.jsonl`, shuffle those lines with `random.seed(2026)`. Then run `python runsat.py all_orig_shuf.jsonl sat_all.log.jsonl 3`.
- `python posctl.py 300 101 -q --plain`
- `python controls.py`
