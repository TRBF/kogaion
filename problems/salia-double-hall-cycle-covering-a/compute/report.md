# Computation report: Salia's double-Hall cycle conjecture (BCC30 Problem 30.19), |A| = 8

## Verdict
**|A| = 8 is NOT decided.** No counterexample was found anywhere. The exhaustive search finished only
for |A| <= 6, plus one of the 19 root cases at |A| = 8 (the case where the smallest Hall violator is a whole
Hamiltonian cycle). The |A| = 7 control run finished only part of its root cases in the time budget. |A| = 9
was not attempted. The machine had load average about 71 on 16 cores (other jobs) for the whole run, so
each of my processes got roughly 25% of a core.

## What was computed (precise ranges, definitions used)
Rainbow reformulation (Barát et al., Problem 2.1). Take A = [n]. An instance is a multiset M of subsets
("types") t of [n] with |t| >= 2, where mult_t is the number of B-vertices whose neighbourhood is t.
* dHp: for all S of size at least 2, sum over t with |t ∩ S| >= 2 of mult_t >= |S|.
* For a set F of edges of K_n, let T(F) be the set of types that contain at least one edge of F.
  F is a **violator** if sum over t in T(F) of mult_t <= |F| - 1.
* G has a 2n-cycle if and only if some Hamiltonian cycle C of K_n is *rainbow*, meaning its n edges have
  distinct B-vertices containing them. This holds if and only if no F ⊆ E(C) is a violator (Hall's theorem).
* Counterexample = dHp holds and every Hamiltonian cycle contains a violator.

The proofs of all reductions used are below. Every exhaustive method was also run on small n and on
*mutated* problems, as controls.

### Reductions used (with proofs)
R1. **B-vertices of degree at most 1 can be deleted.** Such a b never has 2 neighbours in any S, so it
    contributes nothing to N̂(S). A cycle needs each of its B-vertices to have 2 distinct A-neighbours on
    the cycle, so b is never on a cycle.
R2. **WLOG mult_t <= n.** Suppose mult_t > n and we delete one copy of t. For any S with |t ∩ S| >= 2, the
    count is still >= mult_t - 1 >= n >= |S|. Every other count is unchanged. Deleting a vertex cannot
    create a cycle. Repeat until all multiplicities are at most n.
R3. **Hall characterisation.** Assume n >= 3. A 2n-cycle in G has the form a_1 b_1 a_2 ... a_n b_n with
    distinct b_i and {a_i, a_{i+1}} ⊆ N(b_i). This is exactly a Hamiltonian cycle of K_n together with a
    system of distinct representatives (SDR) mapping its edges to B-vertices that contain them. Hall's
    theorem says an SDR exists if and only if |B(F)| >= |F| for every F ⊆ E(C).
R4. **Violators have |F| >= 3.** dHp applied to the pair {u,v} gives at least 2 B-vertices containing the
    edge uv. So |F| = 1 is never a violator. If |F| = 2, then B(F) contains the B-vertices of either single
    edge, so |B(F)| >= 2. Also, proper subsets of E(C) are linear forests.
R5. **Root symmetry breaking.** Each linear forest or Hamiltonian cycle F gets the key
    (|F|, shape(F)), where shape is the sorted list of path lengths, or 'C' for a Hamiltonian cycle.
    Fix a total order on keys. The key is invariant under S_n, and so is the violator property:
    F is a violator in M if and only if π(F) is a violator in π(M). A counterexample has at least one
    violator. Let F* be a violator of minimum key, and choose π mapping F* onto a fixed representative
    rep(σ) of its shape. Then π(M) has rep(σ) as a violator, and *every* forest with a smaller key is a
    non-violator in π(M). So the search splits into one independent root case per shape σ (19 shapes for
    n = 8). In each case the non-violator constraints for all smaller-key forests are added lazily as
    linear cuts.
R6. **Branching (bnb2/bnb3).** A node is a set of linear constraints. If its relaxation (LP) or its
    integer program (ILP) is infeasible, the node is pruned. Otherwise take a Hamiltonian cycle C that is
    not yet forced to be non-rainbow, and list the subsets F_1, F_2, ... of E(C) with key >= key(σ),
    sorted by key. Child i says "F_i is a violator, and F_1, ..., F_{i-1} are not".
    * The children are complete and disjoint: an instance where C is non-rainbow goes to child i, where
      i is the first index whose F_i is a violator.
    * Children with an infeasible LP are dropped.
    * The search terminates: in bnb2, C is rainbow at the node's integer point, so the cycles chosen
      along a branch are distinct. In bnb3, C is "alive", meaning no violator on the current branch lies
      inside it, and the number of alive cycles strictly decreases down a branch.
    * In bnb2, a node whose integer point has no rainbow Hamiltonian cycle is reported as a
      counterexample. In bnb3, a node where no cycle is alive is solved as an ILP, and any integer point
      found is a counterexample.
R7. **Edge-minimality.** This is used only by `cegar.py` and `cegar_sat.py`, which were abandoned as too
    slow. Deleting an incidence (x, b) cannot create a cycle, so a counterexample can be assumed
    edge-minimal under dHp. Suppose deleting x from N(b) breaks dHp at some S. The count at S drops only
    if x ∈ S and |N(b) ∩ S| = 2, and it drops by exactly 1. So S was tight. Hence every incidence (b, x)
    has a tight S containing x with |N(b) ∩ S| = 2.

## Method + files (all under `compute/`, run with `/data/code/conjecturesgobrr/.venv/bin/python`)
| file | what | status |
|---|---|---|
| `cegar.py n` | CP-SAT CEGAR over integer multiplicities with R7 criticality, lazy per-cycle Hall-violator encoding, and a degree-ordering symmetry break | n=3: 2 iterations, n=4: 2 iterations, n=5: 3 iterations (12 cycle constraints), all INFEASIBLE in under 5 s. n=6: solve time grew to 69 s by iteration 4 (log `ctl_n6.log`), then killed. |
| `cegar_sat.py n` | the same with pysat/CaDiCaL incremental solving and unary multiplicities | n=4 and n=5 UNSAT (2 iterations; 8 cycle constraints for n=5; 5 s). n=6 did not finish in 15 min. |
| `rows_sat.py n m` | pure SAT with explicit rows (at most m B-vertices), all (n-1)!/2 cycles encoded up front as Hall violators, and double-lex symmetry breaking | n=5, m<=8: UNSAT. n=6: m=6 UNSAT (3.7 s), m=8 UNSAT (70 s), m=10 UNSAT (332 s), m=12 timed out at 900 s. **CDCL scales badly (Hall/pigeonhole counting).** |
| `bnb.py n` | violator branch-and-bound without symmetry (scipy LP) | n=4: 6 nodes, n=5: 57 nodes (54 s), both NONE. Superseded by bnb2. |
| **`bnb2.py n [--procs P] [--only k]`** | **main exhaustive method**: R1–R6, HiGHS LP/ILP, root split by minimum-violator shape, one checkpoint line per finished root case in `bnb2_n{n}_done.jsonl` | see Results |
| `bnb3.py` | bnb2 with LP points instead of ILP points at nodes | n=4, 5, 6 complete: NONE (n=6: 498 s on 1 process). Not faster here: about 1 s per LP when n=8, because the lazy family rows are dense. |
| `violator_shapes.py n` (log `violator_shapes.log`) | for each linear-forest shape, an ILP asking whether it can be a *minimal* Hall violator under dHp | n=5, 6, 7: **every** shape is feasible, including the whole Hamiltonian cycle. So shape alone gives no pruning. |
| `verify.py file.json` | **independent checker**: brute-force dHp over all S, plus a DFS over 2n-cycles of G with explicit B-vertex use; no matching code | used on every reported instance |
| `heur/sa.c` (`gcc -O2 -o sa sa.c -lm`; `./sa n seed iters mmax`) | HEURISTIC simulated annealing; cost = 20·(dHp deficiency) + number of rainbow Hamiltonian cycles | n=6: best had no deficiency but 8 rainbow cycles (out of 60). n=8, 600 s: stuck at deficiency 1 with 0 rainbow cycles (`heur/sa_n8_s1.err`). That is a trivial near-miss: for example, [8] with multiplicity 7 fails only at S = A. |

**Mutation controls.** These check that the solvers can find counterexamples when they exist. Dropping
the dHp rows with |S| = k makes counterexamples exist. bnb2 and bnb3 found them for n = 5 with k = 3, 4
and 5, and both reported the same set of root shapes. rows_sat also found them for k = n with n = 4, 5, 6.
Every such instance was re-checked by `verify.py`: no 2n-cycle, and dHp fails only at the dropped sizes.
Files: `mutationtest_*.json`.

## Results
| n | method | result | wall time |
|---|---|---|---|
| 3, 4, 5 | cegar, cegar_sat, rows_sat, bnb, bnb2, bnb3 | no counterexample (consistent across all methods) | at most 54 s |
| 6 | bnb2 (8 root shapes, 6 processes) | **no counterexample**; 25 / 43 / 72 / 162 / 71 / 107 / 86 / 3 nodes per shape, ~570 nodes in total | 202 s |
| 6 | bnb3 (independent run, 1 process) | **no counterexample**, 443 nodes in total | 498 s |
| 6 | rows_sat | no counterexample with \|B\| <= 10 | 332 s for m = 10 |
| 7 | bnb2, 7 processes (control; known true by Chen et al.) | PARTIAL, see below | budget exhausted |
| 8 | bnb2, shape C (the minimum violator is a whole Hamiltonian cycle; equivalently every Ham path is rainbow) | **no counterexample** (6 nodes, 600 cuts) | 47 s |
| 8 | bnb2, shape (7,) (the minimum violator is a Hamiltonian path) | did not finish | — |
| 8 | the other 17 root shapes | not run | — |
| 9 | — | not attempted | — |

### n = 7 control (bnb2, 7 processes, `bnb2_n7.log`, started 19:58, killed at the budget limit ~21:50)
Only 1 of the 12 root cases finished: shape (4,) (minimum violator is a 4-edge path), **NONE**, 820 nodes,
47,504 LPs, 1,448 ILPs, 2,832 s wall.

Unfinished cases (last logged node count, wall seconds):

| shape | nodes | wall s |
|---|---|---|
| (1,1,1) | >= 350 | 5575 |
| (1,2) | >= 300 | 5774 |
| (3,) | >= 450 | 5855 |
| (1,1,2) | >= 1289 | 5732 |
| (1,3) | >= 909 | 5813 |
| (2,2) | >= 1200 | 5520 |
| (1,4) | >= 1551 | 2987 |

Shapes (2,3), (5,), (6,) and C were still queued. This suggests the n = 7 tree has at least 10^4 nodes,
and n = 8 is far larger.

### n = 8 (bnb2, `bnb2_n8_s18.log`, `bnb2_n8_s17.log`, checkpoint `bnb2_n8_done.jsonl`)
* Shape C (index 18) is DONE: **NONE**, 6 nodes, 600 lazily added non-violator cuts, 47 s. This proves the
  following, modulo floating-point LP: *there is no counterexample with |A| = 8 in which every proper
  linear forest of K_8 has an SDR, i.e. in which every Hamiltonian path of K_8 is rainbow.*
* Shape (7,) (index 17): unfinished. It reached at least 150 nodes in 4,590 s and was killed.
* Shapes 0..16: not run.

Re-run commands:
* `python bnb2.py 8 --only 18`
* `python bnb2.py 7 --procs 7`
* `python bnb2.py 6 --procs 6`

bnb2 reads its checkpoint file and skips root cases that are already done. Use `--tag` for a fresh run.

## Surprises / conjectures suggested by data
* At n = 5, 6, 7, every linear-forest shape occurs as a *minimal* Hall violator in some dHp instance with
  only n B-vertices. The extremal instances are dominated by the full set A with high multiplicity. So
  local violator structure cannot rule out counterexamples; the obstruction is global.
* The rows_sat data shows that small |B| is not where the difficulty lies: n = 6 has no counterexample
  with |B| <= 10. Without a proof of an upper bound on |B|, though, the row encoding is not exhaustive.
  I could not prove any |B| bound for minimal counterexamples. The tight sets are not closed under
  union, because S -> |N̂(S)| is not supermodular.
* At n = 8, the case "every Hamiltonian path is rainbow" closes quickly: only 5 branchings were needed.
  A hand proof for this case seems plausible. Take a rainbow Hamiltonian path, use dHp on A to get an
  unused B-vertex, and close the cycle.

## Candidate counterexamples
None. Every instance produced in a mutation test was confirmed by `verify.py` to violate dHp at a dropped
size. None of them bears on the conjecture.

## Limitations
* **n = 8 is not decided.** 1 of 19 root cases is done. Throughput was the bottleneck: about 1 s per LP
  with roughly 1.5k dense family cuts, on a machine at load 71. Rough extrapolation from the n = 6 and
  n = 7 trees: n = 8 needs well over 10^5 nodes, which means days of CPU with this Python+HiGHS design.
  Possible improvements:
  - a compiled implementation;
  - a cut pool that persists across nodes;
  - sparser family cuts (only minimal non-violator families, or separation by key size);
  - extra symmetry breaking with the stabiliser of rep(σ).
* LP and ILP infeasibility comes from HiGHS in floating point, with no certificate. The coefficients are
  0/1 and the right-hand sides are small integers, but the "NONE" results are not formally certified.
  Every SAT/positive claim (mutation instances) *is* exactly verified.
* The n <= 6 results agree with the literature (KLLZ proved n <= 6, Chen et al. n = 7). This is a
  consistency check on the pipeline, not new information.
* SA is heuristic only. Its n = 8 run was short and badly tuned (W = 20 trapped it at deficiency 1).
