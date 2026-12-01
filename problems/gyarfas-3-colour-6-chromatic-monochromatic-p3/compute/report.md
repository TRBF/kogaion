# Computation report: Gyarfas AimPL 1.04 (3 colours, chi >= 6, monochromatic P3 = path with 3 edges)

Status: this run was stopped early by the orchestrator because the shared machine ran out of memory. Everything listed
under "Verified" finished. Everything under "In progress / not done" did not.

## What was computed (definitions)
- A counterexample is a graph G with chi(G) >= 6 and E(G) = E0 + E1 + E2 (disjoint) where each (V, Ei) is P3-free,
  i.e. a disjoint union of stars and triangles. Call such a G "decomposable".
- Decomposability passes to subgraphs. So a minimal counterexample is 6-critical, connected, has min degree >= 5,
  has no vertex N(v) contained in N(u) for a non-neighbour u, is K6-free (K6 is not decomposable since R(P4,P4,P4)=6,
  re-checked by SAT below), and satisfies the Kostochka-Yancey bound |E| >= KY(n) = ceil((28n-18)/10).
- Upper side (re-derived, not computed). A P3-free graph on m vertices has m - (#star components) edges. That is at
  most m if 3 | m and at most m-1 otherwise. So every subgraph H of a decomposable G has |E(H)| <= 3|V(H)|, with equality
  only if all three classes are triangle factors of H. Hence G is 6-degenerate, so chi <= 7. A 7-critical subgraph has
  min degree >= 6, so it is 6-regular, and Brooks gives K7. But K7 would need three triangle factors on 7 vertices,
  which is impossible. So **chi(G) <= 6 always**, using only the star/triangle structure lemma and Brooks' theorem.
  The open question is whether chi = 6 can happen. Degeneracy alone does not give 5: average degree < 6 only yields
  a vertex of degree <= 5. No Brooks-type refinement to 5 was found or claimed.
- Edge window for a minimal counterexample on n vertices: KY(n) <= |E| <= 3n - S, where S = total number of star
  components (S >= 3 if 3 does not divide n). This gives n=12: 32..36; n=13: 35..36; n=14: 38..39; n=15: 41..45.

## Method + files (all under compute/v2/)
- `colfilt.c` (gcc -O3): DSATUR exact 5-colourability filter for graph6 input. It was written independently of
  the older `../mixed/chi6filter.c`.
- `run_geng.sh n emin emax mod P`: runs `geng -c -d5 n emin:emax` (all parts) piped into colfilt, giving `out/chi6_n<n>.g6`.
- `decomp2.py file.g6 P`: SAT (CaDiCaL 1.5 via pysat) test of decomposability, with certificates written to `*.decomp.json`.
- `colcheck_sat.py`: a third, SAT-based 5-colourability check used to cross-check colfilt.
- `controls.py`: sanity checks.
- `cegar.py n [maxit] [type]` and `run_cegar.sh n P`: CEGAR search for a minimal counterexample on exactly n vertices.
  - Class 0 is WLOG the class with the most edges. It is fixed to each canonical star+triangle forest type allowed by
    the S budget. Classes 1 and 2 are SAT variables.
  - Constraints: min degree 5, KY edge bound, K6-free, no dominated vertex, and lex-leader symmetry breaking on the
    generators of Aut(F0) x (swap classes 1,2).
  - Loop: find a candidate G, compute an exact (balanced-first) 5-colouring f, then add the clause
    OR_{f(u)=f(v)} e_uv. UNSAT for every type means no minimal counterexample on n vertices.
  - Soundness: the target set is invariant under vertex permutations, and the CEGAR clauses are implied by
    non-5-colourability. So the lex-min element of any orbit survives.
  - `KTARGET=5` runs the same pipeline as a positive control (looking for decomposable non-4-colourable graphs).
- `cegar_tri.py n lin|gen`: the same CEGAR restricted to unions of three triangle factors. `lin` means edge-disjoint
  (Garrison Q1); `gen` allows shared edges (Aharoni et al. Q1.8).
- `defect.py`: MaxSAT minimum number of edges whose removal makes a graph decomposable. Exploratory only.

## Results: verified
| check | result |
|---|---|
| K3, K4, K5 decomposable; K6, K7 not; 3 parallel classes of AG(2,3) decomposable; C5 v K3 (chi 6) not | as expected (controls.py) |
| geng+colfilt, n=6..10 (edges ceil(5n/2)..3n, mindeg 5, connected): # non-5-colourable | 1, 2, 4, 15, 176 |
| same counts from old chi6filter.c (../mixed) and, for n=10, from the SAT colouring check over all 58,517 geng graphs | identical lists |
| decomp2 on all chi>=6 graphs n=6..10 | **0 decomposable** |
| geng+colfilt n=11 (28..33 edges): 6,937,449 graphs read, 4,949 non-5-col; n=12 (32..36 edges): 1,060,130,460 read, 222,159 non-5-col | counts identical to old run |
| CEGAR (KTARGET=6) n=8,9,10,11,12,13, all class-0 types | **all UNSAT**, so no minimal counterexample on <= 13 vertices (relies on KY 2014 + criticality facts) |
| CEGAR positive control KTARGET=5 | finds K5 at n=5, none at n=6,7, finds graphs at n=8,9 (out/controls/) |
| triangle factors: lin n=9,12,15; gen n=9,12 | all UNSAT (every such union is 5-colourable) |
| min defect (MaxSAT: fewest edges to delete before G splits into 3 P3-free classes) over chi>=6 graphs, n=6,7,8,9,11 | 2, 4, 3, 3, 3 (n=11 histogram {3:53, 4:2544, 5:2333, 6:19}); n=10 not run (killed) |

CEGAR iteration counts for n=13: types t=0..4 triangles needed 4, 29, 270, 1288, 776 iterations. The largest took
698 s on a heavily loaded machine. Logs: out/cegar_n12.log, out/cegar_n13.log.

No candidate counterexample was found, so there are no certificates.

## In progress / not done (when killed)
- decomp2 on out/chi6_n11.g6 and out/chi6_n12.g6 had not been run. This is the independent geng-route confirmation of
  n=11,12. The CEGAR route already covers these n.
- geng n=13 (35..36 edges, about 3.65e9 graphs, about 2 CPU-hours) was partial. The partial output was deleted and must
  be rerun.
- cegar_tri n=15 gen was interrupted. n=18 and 21 were not started.
- CEGAR n=14, 15, 16 were not started (5, 6, 6 types).
- defect.py was not run for n=10 (killed) or n=12. The n=11 run finished after the stop order: the shell loop moved on to n=11 when I killed the n=10 workers. Nothing is running now.

## Resume (from repo root, 16-core/64 GB VM)
```
cd problems/gyarfas-3-colour-6-chromatic-monochromatic-p3/compute/v2
gcc -O3 -march=native -o colfilt colfilt.c
PY=../../../../.venv/bin/python
$PY decomp2.py out/chi6_n11.g6 16; $PY decomp2.py out/chi6_n12.g6 16        # minutes
./run_geng.sh 13 35 36 2000 16 && $PY decomp2.py out/chi6_n13.g6 16       # ~2 CPU-h geng
./run_cegar.sh 14 5; ./run_cegar.sh 15 6; ./run_cegar.sh 16 6              # hours each? untested
for n in 15 18 21; do $PY cegar_tri.py $n lin; $PY cegar_tri.py $n gen; done
```
To regenerate n <= 12, run `./run_geng.sh n ceil(5n/2) 3n 1 P` for n <= 11, and `./run_geng.sh 12 32 36 240 P`
(about 65 CPU-min). `out/chi6_n12.g6` is 2.9 MB.

## Surprises / conjectures (not verified facts)
- CEGAR effort grows sharply with the number of class-0 triangles, from 0-30 iterations to about 1300. This suggests
  triangle-rich decompositions are the hard case, consistent with the literature's focus on triangle factors.
- Near-miss data (n=6..9 and 11; n=10 not run): every chi>=6 graph needs at least 3 edges deleted before it splits, except K6 (2). The minimum is 3 at n=8, 9 and 11.

## Limitations
- The n <= 13 CEGAR result depends on the Kostochka-Yancey bound and on standard 6-critical properties. The CEGAR code
  itself has only been cross-checked against the geng route for n <= 10 (both give none).
- Every claim of "UNSAT" comes from CaDiCaL via pysat, with no DRAT proofs.
- Lex-leader symmetry breaking was applied to generators only. This is sound but not independently tested beyond the
  positive control.
