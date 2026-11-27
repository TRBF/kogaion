# Verification report

Claim checked (from `compute/report.md`): α(KG(T_N)) = C_{N-3} for N = 10 (429) and N = 11 (1430), and the only maximum intersecting families are the N ear-stars, for N = 7..11.

Method: I reimplemented everything independently: my own enumerator, my own CNF encoding, CaDiCaL plus drat-trim, and a HiGHS MIP as a second engine at N ≤ 9. I did not reuse any of their enumeration or encoding code. Code and logs are in `verification_compute/`. Date: 2026-11-27. The machine load was about 80–130, and every job ran with `timeout` on at most 4 cores.

## Statement fidelity: MATCHES (with one note)

- **Source.** I fetched the MO 114646 body myself through the StackExchange API. It says: "T_n = all triangulations on an n-gon using (n−3) non-intersecting diagonals … |T_n| = C_{n−2} … every two triangulations of S have a common diagonal. Problem: show |S| ≤ |T_{n−1}|." Since |T_{n−1}| = C_{n−3}, the bound in the claim is the right one.
- **Definitions used by both computations:**
  - A triangulation is a set of N−3 pairwise non-crossing diagonals of the convex N-gon. Sides are excluded; my enumerator excludes the root side (0,N−1) and asserts b−a ≥ 2.
  - "Intersecting" means the two triangulations share at least one diagonal. Sharing only a side or a triangle does not count.
  - These match Kalai, OSSS and Leader–Tan.
- **Ear.** An ear is a diagonal {i, i+2 mod N}, i.e. one that cuts off a single triangle. An ear-star is the set of all triangulations containing that ear, and its size is |T_{N−1}| = C_{N−3}.
- **Note on uniqueness.** The uniqueness clause ("equality only for the N ear-stars") is **not** part of Kalai's question. It is Ellis's strict-EKR strengthening (survey Conj. 5.20; OSSS remark that EKR "might be strict"). The claim is fine as long as it is labelled as Ellis's version.

## What my independent computation established

### 1. Enumerator (`verification_compute/enum_tri.py`)

- **How it works.** It generates Dyck words, reads each as the preorder of a full binary tree, and treats that as a parenthesization of the polygon sides e_0…e_{N−2}. Each sub-product over sides a..b becomes the chord (a, b+1). The code uses an explicit stack, no recursion and no memoisation. This is a different route from their Catalan-recursion code (`tri.py`) and their flip-BFS code (`rc2_check.py`).
- **Checks.** Every output has N−3 pairwise non-crossing diagonals, the outputs are pairwise distinct, and the count equals Catalan(N−2): 42, 132, 429, 1430, 4862 for N = 7..11.
- **Why that is enough.** Any N−3 pairwise non-crossing diagonals form a triangulation, so these checks show the list is exactly T_N.
- **Cross-check.** My Kneser edge counts match theirs: 273 for N=7 and 2436 for N=8 (their checker reports these too). For N=9 and N=10 I get 23,391 and 237,090 edges.

### 2. Exact upper bound by SAT with a DRAT certificate (`make_cnf.py`)

**Variables.** x_t for each triangulation t.

**Clauses:**
- **(1) Disjointness.** For every pair of diagonal-disjoint triangulations, (¬x_s ∨ ¬x_t).
- **(2) Class variables.** I greedily partition T_N into classes P_j. Each class is a set of *pairwise disjoint* triangulations, i.e. a clique of the Kneser graph; the code asserts this. Each class gets y_j ↔ ∨_{t∈P_j} x_t.
- **(3) Cardinality.** Σ y_j ≥ K, encoded as "at most m−K of the ¬y_j are true" with my own Sinz sequential counter.

**Why the encoding is correct.**
- Under (1), each class contains at most one chosen triangulation. So Σ_t x_t = Σ_j y_j, and the CNF is SAT exactly when an intersecting family of size ≥ K exists.
- `test_counter.py` checks the counter exhaustively for m ≤ 4, R ≤ 3.
- Sanity runs: K = C_{N−3} is SAT for N = 7, 8, 9. Each model was decoded by `check_model.py` and brute-force checked; each turned out to be an ear-star.

**Results (CaDiCaL 2.x, then drat-trim):**

| N | K = C_{N−3}+1 | classes m | vars / clauses | CaDiCaL | drat-trim |
|---|---|---|---|---|---|
| 7 | 15 | 17 | 93 / 414 | UNSAT | **s VERIFIED** |
| 8 | 43 | 49 | 475 / 3,247 | UNSAT | **s VERIFIED** |
| 9 | 133 | 155 | 3,994 / 30,927 | UNSAT, 3 s | **s VERIFIED** (4 s) |
| 10 | **430** | 484 | 28,050 / 291,705 | UNSAT, 442 s CPU | **s VERIFIED** (1,469 s) |
| 11 | 1431 | 1,601 | 278,633 / 3,057,461 | see "N = 11 status" below | – |

The lower bound α ≥ C_{N−3} comes from the ear-star (checked by their `checker.py` and by my own SAT models). Together with the table this gives **α(10) = 429, certified by a DRAT proof checked by drat-trim**.

### 3. Second engine at N ≤ 9 (`mip_highs.py`)

- **Formulation.** A HiGHS 1.16 branch-and-cut MIP whose constraints come from a greedy edge-clique cover of the Kneser graph. HiGHS is unrelated to CP-SAT and RC2.
- **Results.** N=8 is optimal at 42 and N=9 is optimal at 132, both solved at the root node.
- **N=10.** The run was still in presolve probing after about 2,900 s under the load, so I killed it. N=10 therefore rests on the DRAT certificate above, not on the MIP.

### 4. Uniqueness

**Encoding.** I added, for each of the N ears e, the clause ∨_{t ∌ e} x_t ("the family is not contained in the star of e"), and set K = C_{N−3}.

**Why UNSAT proves uniqueness.**
- UNSAT means every intersecting family of size ≥ C_{N−3} lies inside some ear-star.
- Each ear-star has exactly C_{N−3} members, so such a family *is* that ear-star.
- The N ears are distinct diagonals for N ≥ 5, so there are exactly N maximum families.

| N | K | CaDiCaL | drat-trim |
|---|---|---|---|
| 7 | 14 | UNSAT | **s VERIFIED** |
| 8 | 42 | UNSAT | **s VERIFIED** |
| 9 | 132 | UNSAT | **s VERIFIED** |
| 10 | 429 | UNSAT, 623 s CPU | **s VERIFIED** (1,320 s) |
| 11 | 1430 | see "N = 11 status" below | – |

**Cross-check of their "largest family not inside any ear-star" numbers** (my SAT runs, models brute-force checked):
- N=7: 11 is SAT and 12 is UNSAT, so the value is 11.
- N=8: 32 is SAT and 33 is UNSAT, so the value is 32.
- N=9: 107 is SAT; 108 timed out after 1,200 s wall. So 107 is confirmed as a lower bound only.

These agree with their 11, 32 and 107.

### 5. Their artifacts

I ran `compute/verify_all.sh` with `DRATTRIM=tools/drat-trim/drat-trim`. Everything passed:
- The cert files for N = 6..11 list exactly T_N, and the ear-star families are intersecting and of size C_{N−3}.
- The stored "non-star" families for N = 7, 8, 9 are valid.
- The stored CNFs for N = 6, 7, 8 regenerate byte-identically and contain exactly the disjointness clauses.
- The DRAT proofs for N = 6, 7, 8 give **s VERIFIED**.

## Issues found

1. **`compute/checker.py`, docstring item 4 — MINOR.** The checker does not check the cardinality part of their CNFs; the docstring itself says "no – … random/extreme assignments only". Their `write_cnf_independent.py` does contain a correct one-directional soundness argument (s(i,j) := [#true among x_1..x_i ≥ j] satisfies every clause), and I checked it by hand. So their N ≤ 8 DRAT results stand. The docstring is just muddled.
2. **`compute/report.md`, N = 11 upper bound — GAP in their evidence.** It rests on a single solver run (RC2/Glucose, 496 s) with no certificate. My independent N = 11 run had not finished when this report was written (see "N = 11 status" below).
3. **`compute/report.md`, uniqueness for N = 10, 11 — GAP in their evidence.** This came from RC2 `enumerate()` with blocking clauses added during enumeration. It is correct only if PySAT's incremental RC2 handles hard clauses added mid-enumeration correctly, and their own report says so. At N = 10 this is now superseded by my DRAT-verified "not inside any ear-star" UNSAT. At N = 11 it is still only their RC2 run.
4. **Uniqueness clause — MINOR, statement labelling.** As noted under statement fidelity, uniqueness is Ellis's strengthening, not Kalai's problem.
5. **Their CP-SAT and RC2 N = 10 results — no problem.** These are consistent with my certificate.

## N = 11 status

Both of my N = 11 runs were still running in CaDiCaL when I handed back:
- α ≤ 1430, i.e. K = 1431 UNSAT;
- uniqueness, i.e. K = 1430 plus the no-ear clauses UNSAT.

**Progress.** After about 85 min wall they had used about 1,320 s and 770 s of solver CPU (roughly 135 s of CPU per 10 min wall, because the load was about 80). For comparison, N=10 needed 442 s CPU, so the N=11 runs may need many hours.

**How they run.**
- The runs are detached in `verification_compute/work/` (`run11.sh`, `run_ne11.sh`).
- `post11.sh` (also detached) waits for them and then runs drat-trim automatically.
- The results land in `work/vc_11_1431.out`, `work/ne_11_1430.out` and `work/*_11_*.dratcheck.log`. Look for `s UNSATISFIABLE` from CaDiCaL and `s VERIFIED` from drat-trim.

**Upgrade rule.** If both show `s UNSATISFIABLE` and `s VERIFIED`, the N = 11 verdicts below become CORRECT.

## Verdict

- **α(10) = 429: CORRECT.** I established this independently with my own enumerator and my own encoding: CaDiCaL UNSAT, DRAT proof **s VERIFIED** by drat-trim, plus an explicit ear-star of size 429.
- **α(11) = 1430: GAP (not independently confirmed).** The lower bound is verified. The upper bound rests only on their single RC2 run; my independent run is unfinished.
- **Uniqueness (Ellis's version):**
  - **N = 7, 8, 9, 10: CORRECT**, by DRAT-verified UNSAT certificates.
  - **N = 11: GAP**, resting only on their RC2 enumeration.

## Confidence in verdict

**High for N ≤ 10.**
- The certificate chain is my enumerator (asserted Catalan counts, non-crossing checks), my CNF (clique classes asserted, counter tested exhaustively, SAT sanity at K = C_{N−3}), and a drat-trim-checked UNSAT.
- What remains trusted is drat-trim, the Python CNF generation (short and asserted), and the two simple lemmas: "a size-C_{N−3} family inside an ear-star equals it", and the y-class equivalence.
- It also agrees with three other computations: their CP-SAT, their RC2, and my HiGHS run at N ≤ 9.

**N = 11** is pending my run.

## Files

`verification_compute/`:
- `enum_tri.py`, `graph.py`, `make_cnf.py`, `test_counter.py`, `check_model.py`, `mip_highs.py`, `reproduce.sh`
- `tri_N*.txt`
- `logs/`: `mip_N9_max.log`, `mip_N10_max.log` (killed), `small.log`, `make_*.log`
- `work/`: CNFs; DRAT proofs (N ≤ 9 plain; N = 10 `vc_10_430.drat.xz` (xz) and `ne_10_429.drat`); `*.out`; `*.dratcheck.log`
