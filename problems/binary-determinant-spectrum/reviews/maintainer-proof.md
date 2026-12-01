VERDICT: CORRECT WITH GAPS (minor; none fatal). Confidence about 85% that the theorem is true as stated; about 90% that the proof argument has no mathematical error. The rest is unexecuted-code risk: I was not permitted to compile or run gram.c/decomp.c here.

# PR #2 (c-delort), binary-determinant-spectrum: adversarial proof review

Scope: statement.md, writeup.tex, compute/report.md, src/gram.c (read in full), src/decomp.c (read in full), sat_decomp.py, analyze.py, conj.py, pat.sh, run_all.sh. I formed this verdict before reading verification*.md.

Checks I ran myself (Python only, all in /home/trbf/.claude/jobs/af042333/tmp/pr2/verifier/):
- cmp.py: parsed spectrum12_arch.html.
- wit.py: exact determinants of all 812 witnesses.
- gj.py: tested the fraction-free Gauss-Jordan adjugate routine against sympy on 300 Gram matrices.
- lem2.py: brute-forced the lex-max representative at n=6.
- mysat2.py: my own SAT encoding run on 84 sampled non-conjectured candidates plus positive controls.

## 1. Statement fidelity: MATCHES

- **Conjectured list.** I compared conj.py with spectrum12_arch.html using a script. Both give the same set of 812 values (symmetric difference empty), including 73 values >= 739, and the smallest missing value is 739. Writing out the theorem's set C from writeup.tex and adding [0,738] gives the same set. The 24 "non-conjectured" values listed in the writeup are all outside the list. 2·811+1 = 1623 is consistent.
- **Lemma 0 (the order 11 vs order 12 convention).** Correct. Subtracting row 1 gives det R = det(-2B) = (-2)^11 det B. Every ±1 matrix normalises to first row and column +1 without changing |det|, and then B = (J-R')/2 is a 0-1 matrix. The archived page's "n=12" means ±1 order 12 with values det/2^11. That matches the theorem.
- **Source question.** It asks for the signed set of determinants. The theorem gives S_11, and the signed set is S_11 ∪ -S_11 by a row swap. That is fine.
- **Status.** PARTIAL is right. The source question covers all n, and only n=11 (0-1) is settled. Nothing is formalised.
- **Literature.** A quick search found Sfyrakis (2022, tandfonline), which still lists order 12 as conjectured. I found nothing that settles it earlier.
- [MINOR] writeup §1 says the 0-1 spectrum is known for "n = 12 (Brent, Orrick, Osborn, Zimmermann 2011)". According to spectrum.html, as V1 quotes it, ±1 order 13 is known, but I did not confirm that BOOZ 2011 (a paper on orders 19 and 37) is the right source. The attribution needs checking. The main claim is unaffected.
- [MINOR] "Verifier V1 compared the two token by token" should be backed by a script or by the maintainer's own check. My check above does that.

## 2. Completeness of the enumeration

**Lemma 1 (parity classes): correct.**
- d(u,w) = wt u + wt w - 2|overlap|, so u·w = 12-2d is 0 mod 4 within a class and 2 mod 4 across classes.
- Negating a row maps weight w to 12-w, which keeps the parity, so classes are preserved under switching.
- |G_ij| = 12 would force det = 0.
- In gram.c, `vals` is built from `r = N%4` (same class) and `(N+2)%4` (cross), with |v| <= N-2. That gives {0,±4,±8} and {±2,±6,±10}, as claimed.

**Pattern p_a: correct.**
- pat.sh puts E at positions 1,3,..,2a-1. Any G can be permuted so its smaller class sits on those positions.
- a=0 is the all-O pattern. a=6 has an extra class-swapping symmetry, which is simply not used; that is sound.
- Class labels only enter through same/cross comparisons.

**Lemma 2, (S) and (L): correct as necessary conditions.**
- (S): switching j changes only column j and later columns. Entries before the first nonzero in column j are 0, and the first nonzero changes sign. key(v) = 2|v|+[v>0] is injective and ranks +v above -v.
- (L): the transposition (j k) with j<k in the same class, followed by switching position j by ε, leaves columns 1..j-1 unchanged (they contain no row j or k). It replaces column j with ε(G_1k..G_{j-1,k}).
- Code: `if (!seen_nz && v < 0) continue;` implements (S). The loop over j with `cls[j]==cls[x]` and `j>t`, comparing key(±v) with key(G[t][j]) and tracking strictness in `nst`, implements (L) for k = x, restricted to rows t <= j-1. Pairs (j,k) with k later than x are checked when column k is filled.
- My brute force (lem2.py) did 40 random 6×6 cases. It took the exact lex-max over all class-preserving permutations × 2^6 switchings and confirmed that (S) and (L) always hold under this key.

**Lemma 3 (pruning bound): correct.**
- Relaxation: b^T M^{-1} b = max_y (2b^T y - y^T M y). Restricting y to vectors supported on P gives b_P^T M_PP^{-1} b_P. The direction is right.
- Case split: either all |b_j| = 2, giving 4 min_s s^T G_PP^{-1} s, or some |b_j| >= 6. In the second case |b_P|^2 >= 4(p-1)+36 = 4p+32, and the bound by |b|^2/λ_max with Gershgorin λ_max <= Λ is valid. Taking the minimum of the two lower bounds is valid.
- `forced_same = (12%4!=0) = 0` and `forced_cross = 1`, so P is exactly the placed rows of the other class.
- Hadamard on the Schur complement, with S_ii = 12 - b_i^T G_m^{-1} b_i, is correct. Multiplying the upper bounds is fine because each S_ii > 0. `F<0 → 0` just prunes, which is valid.
- Flooring: `fl = floor(2^20·L)` <= 2^20·L, so `F = 12·2^20 - fl` >= 2^20(12-L). The direction is right.
- Gray code: fixing s_0 = +1 is justified by s → -s symmetry. The update val - 4 s_k (w_k - A_kk s_k) equals s'^T A s' (I checked the algebra). The loop visits all 2^{p-1} sign vectors.
- Adjugate: the fraction-free Gauss-Jordan routine gave exactly det and adj(G) in all 300 random tests (sizes 1..11). Production also exits if the diagonal is not constant.
- Column-wise bound: dx[t] = det G[{1..t,x}] by the Sylvester/Bareiss recurrence. I checked the `col` and `dx` update formulas against a^{(k)}_{ij} = det G[{1..k,i},{1..k,j}], using symmetry for `LU[x][k]=col[k][k-1]`.
- The bound det G_{m+1} <= det G_m · dx[t]/det G_t is the relaxation with P = {1..t}.
- "Factors from G_m stay valid for completions" is correct. The factors for positions m+2..N use P ⊆ {1..m} ⊆ {1..m+1}, and the relaxation holds for any subset of placed rows.
- dx[t] <= 0 is a non-positive principal minor, so G is not positive definite.

**Floating point: correct.**
- D_T = (739·2^11)^2 ≈ 2.29e12 < 2^53, and the code exits if D_T >= 2^53.
- Each Fnum <= 12·2^20 is exact. A product of at most 11 of them has relative error about 1.3e-15.
- `needd` adds one division. The pruning test `lhs < rhs*(1-1e-10)` is conservative.
- `needd` is a global, but dfs saves it before overwriting and restores it after coldfs. All early returns happen before the overwrite. I found no stale state.
- Per-level arrays (colL/dxL/bcolL[m], Fnum[m]) do not alias across recursion levels.

**Overflow:** none.
- [MINOR] The report says "positive-definite minors <= 12^12", but col[t][k] are non-principal minors of a submatrix not yet known to be positive definite. Hadamard still bounds them by 12^11·11^5.5 ≈ 4e17, so their squares are about 1.5e35 < 2^127. The claim is true, but the stated reason is wrong.
- [MINOR] Production gram.c does not check that the Bareiss divisions are exact. They are exact by Sylvester's identity, and the CHECKADJ build checked them at T=800.

**Branches that discard nodes:** I listed every `return`/`continue` in dfs/coldfs/output_final.
- The split filter is a no-op with njobs=1, which run_all.sh uses.
- (S), (L), dx<=0, the column bound, the node bound, and in output_final the non-square, non-multiple-of-2^11 and v<T filters. The last three are Lemma 4.
- Nothing else discards nodes. The diagonal is fixed at N, and every off-diagonal entry ranges over the full Lemma 1 value set.

[GAP, not fatal] **No independent execution by me.** The sandbox refused to compile the PR's C code. The soundness of the actual run therefore rests on my line-by-line reading plus the PR's own reruns. Those include an independently written enumerator (V2), which I have not rerun. The argument as written has no gap I could find.

[GAP, minor] The writeup's completeness paragraph says it discards nodes when "a leading minor is non-positive". The code discards on non-leading principal minors det G[{1..t,x}], which is equally valid. This is a wording fix only.

**Lemma 4:** correct. 2^11 divides det R by Lemma 0, and det G = (det R)^2.

## 3. Decomposition

- **H-invariance:** correct. QGQ^T = (QR)(QR)^T. It is not even needed, because both the frame search and the SAT check were run on all 7,455 matrices, not just the 49 representatives.
- **decomp.c is sound:**
  - Column negation lets row 1 be all +1.
  - Frames are column sets that agree on the fixed rows. Permuting columns inside a frame preserves those rows and RR^T, so putting the +1 entries first loses nothing.
  - The constraint Σ_f c_i(f)·x_f = (G_ik + Σ c_i w_f)/2 is the dot-product condition. Parity failure returns, and that is correct.
  - The only pruning is that the remaining frames cannot reach the target (`rem > sp || rem < -sn`), which is a constraint violation.
  - No node limit is used in run_all.sh. Frame refinement is correct.
- **sat_decomp.py is sound:**
  - y ↔ (a ↔ b) and exactly (12+G_ij)/2 agreements, which is the right count.
  - Row 0 is all +1, and columns are non-increasing in lex order on rows 1..n-1. Negate columns first, then sort: sorting does not disturb row 0. That is sound.
  - The e_r auxiliaries are fully defined: e → (prev ∧ a=b) and (prev ∧ a=b) → e. So e can never be true for unequal prefixes, and the encoding does not over-constrain.
  - SAT models are asserted against G.
- **My own SAT check.** I wrote my own encoding (totalizer cardinality, my own lex clauses, CaDiCaL).
  - The nonconj file's SHA-256 starts with cf611f8e (matches), it has 7,455 lines, and none has a conjectured or below-739 value.
  - All 84 sampled candidates had exact det = (v·2^11)^2 and were UNSAT.
  - Three conjectured candidates (v = 1024, 1053, 1215) were SAT as positive controls.
- V3's log has 7,455 entries, all with solver rc=20 and drat VERIFIED, with per-value counts exactly matching the report's tally. I did not rerun drat-trim.

## 4. Other risks

- **Lower bound:** I recomputed all 812 witnesses exactly (Fraction elimination). Every one is an 11×11 0-1 matrix with the claimed |det|, and the set of values equals the conjectured list exactly.
- [GAP, minor] The step from the full 392,206-candidate list to the 7,455-line nonconj file is not reproducible from committed files, because the full list is gitignored and has to be regenerated. analyze.py's classification logic is correct (`(conjf if v in known else nonconj)`). The summary's "known_values_ge_T_missing_from_candidates" and value tally are consistent with what is committed.
- Values above 1458 need no separate argument, because the enumeration has no upper threshold.
- Duplicate removal in analyze.py only drops identical lines. That is harmless.

## Comparison with the PR's own verifier reports (read after forming the verdict)

- V1 says CORRECT, and its audit agrees with mine on every lemma. V1 also notes that the relaxation lemma had no proof in the report. The writeup now includes it (Lemma 3.1), and I checked it.
- V2 says CORRECT, from an independent enumerator with the same 97 values and 24 non-conjectured values. V2 states "all minors are of PD-checked submatrices ≤ 12^12". That is about its own code. The analogous statement for gram.c is not literally true, but it is harmless (see the overflow item above).
- V3 checked only the decomposition and witnesses, with DRAT, and explicitly flags enumeration completeness as not checked by V3. That is consistent with the GAP I flag. V1 and V2 cover it, and so does this review by reading, but none of us has a formal proof.
- verification.md notes that the cadical 3.1.0 binary sometimes prints invalid SAT models. That does not affect the UNSAT proofs, which are DRAT-checked, and the PR's own pipeline used pysat cadical153.
- None of the reports found a fatal issue, and neither did I. The remaining risk is implementation-level and uncertified: enumeration completeness rests on two independent unverified programs. That justifies "needs expert review" and PARTIAL status, not a higher status.
