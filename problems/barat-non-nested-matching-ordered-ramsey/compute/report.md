# Computation report: R(n) for monochromatic non-nested matchings (Barát–Gyárfás–Tóth Conj. 2.5)

## What was computed (precise ranges, definitions used)
- Vertices 1<…<m of K_m. Disjoint edges ij (i<j), st (s<t) are NESTED iff i<s<t<j or s<i<j<t. A matching is
  non-nested (NN) if no two edges are nested (crossing and separated pairs allowed). R(n) = least m such that every
  red/blue colouring of E(K_m) has a monochromatic NN matching with n edges. No modification of the problem.
- Key fact used by the fast searchers (and NOT by the brute-force verifiers): an n-matching is NN iff, listing edges
  by left endpoint l_1<…<l_n, the right endpoints also increase (r_1<…<r_n). So NN n-matchings on a 2n-set
  correspond to Dyck words of length 2n (k-th '(' paired with k-th ')'), giving C(m,2n)·Cat(n) of them on [m].
  The finder scans 1..m keeping the FIFO queue of open lefts (a bitmask), with memoised failures.
- For each n=2..7: decided SAT/UNSAT at m=3n-2 and m=3n-1. For n=8: m=22 SAT; m=23 only partially (cubes, see below).

## Results
| n | 3n-1 | m=3n-2 (colouring w/o mono NN M_n) | m=3n-1 UNSAT certificate(s) | R(n) |
|---|------|------------------------------------|-----------------------------|------|
| 2 | 5  | SAT, verified by 2 brute-force checkers | full CNF + 2 subset CNFs, all DRAT-verified | **5** (control, published) |
| 3 | 8  | SAT, verified ×2 | full CNF + 2 subset CNFs, DRAT-verified | **8** (control, published) |
| 4 | 11 | SAT, verified ×2 | full CNF (4,621 cl.) + CEGAR subset (1,669) + lazy subset (735), DRAT-verified | **11** |
| 5 | 14 | SAT, verified ×2 | full CNF (84,085) + CEGAR subset (13,083) + lazy subset (5,777), DRAT-verified | **14** |
| 6 | 17 | SAT, verified ×2 | full CNF (1,633,633 cl.; cadical 58 s CPU, drat-trim 348 s) + lazy subset (35,519), both DRAT-verified | **17** |
| 7 | 20 | SAT, verified ×2 | lazy-generated subset, split into 4 cubes on edges (1,2),(19,20); each cube CNF DRAT-verified (137–174k clauses each). Monolithic 236,751-clause subset: cadical UNSAT (1281 s), drat-trim (see note) | **20** |
| 8 | 23 | m=22 SAT, verified ×2 (numpy brute force over 74613·1430 candidates; Python DFS) | INCOMPLETE: 16 cubes on edges (1,2),(22,23),(2,3),(21,22); see state below | 23 ≥ R(8) ≥ 23? — only R(8) ≥ 23 established |

So **R(n) = 3n−1 for n = 2,…,7** (n=4..7 machine-certified here); the BGT conjecture holds in every computed case.
No deviation found. For n=8 only the (known) lower bound R(8) ≥ 23 is certified; the upper bound R(8) ≤ 23 is not finished.

### Lower-bound colourings (all found by the solver, all of ONE explicit ordered form)
For every n=2..8 the solver's colouring of K_{3n-2} is: A=[1,n-1], B=[n,2n-1], C=[2n,3n-2];
red = edges inside A, edges A–B, and the single edge (1,3n-2); everything else blue.
Also checked (numpy brute force, n=3..7): the same colouring with (1,3n-2) blue also works.
Note this is NOT the classical Cockayne–Lorimer colouring (red K_{2n-1}); unordered it would fail (blue K_{2n-1} on B∪C
plus blue A–C edges contain a blue n-matching) — it uses the order: every A–C edge nests over all of B.

## Certificates / soundness argument
UNSAT certificate for (n, m=3n-1) = CNF + DRAT proof checked by drat-trim, where the CNF consists of
(i) the unit "edge (1,m) red" (valid WLOG by colour swap), (ii) for n=7, two cube units, and (iii) clauses each of
which is "the n edges of some NN n-matching are not all red" (all-positive) or "... not all blue" (all-negative).
Every clause of type (iii) is re-validated by `log_to_cnf.py` directly from the definition (n distinct edges,
2n distinct endpoints, no pairwise nesting, uniform sign) before the CNF is written, so each CNF is a sub-formula of
the full formula (plus valid unit / cube units); its UNSAT implies the full statement. The 4 n=7 cubes are the 4 sign
patterns of vars 1 = edge(1,2) and 190 = edge(19,20) — exhaustive.
Variable numbering: edge (i,j), i<j, lexicographic from 1 (var(1,2)=1, …); var TRUE = blue.

## Method + files (all under this compute/ dir)
- `nn.py` — Python finder (FIFO DFS) + C wrapper; `test_nn.py` validates Python finder vs brute force over all
  matchings (6000 random cases, m≤9); `test_nnc.py` validates C finder vs Python finder (20000 cases, m≤16).
- `nnfind.c` (→ `nnfind.so`, `prop/nnfind.o`) — C finder (and nn_find2 variant, used only in an abandoned mode).
- `cegar.py n m [K] [symx]` — pysat/CaDiCaL CEGAR (used for n≤6 m=16; outputs `out/n*_m*.{json,cnf}`, matchings JSON).
- `full_cnf.py n m out` — the FULL formula (all C(m,2n)·Cat(n) matchings ×2 colours + unit). Used n≤6.
  (`out/full_n6_m17.cnf` deleted for disk, 40 MB; regenerate: `python full_cnf.py 6 17 out/full_n6_m17.cnf`, ~15 s.)
- `prop/nnprop.cpp` (→ `prop/nnprop`) — CaDiCaL 3.1.0 + IPASIR-UP external propagator: on every partial assignment
  it searches the red-assigned and blue-assigned graphs for an NN n-matching and adds the corresponding clause (plus,
  with symx=1, its reversal image and colour-swapped copies); logs all clauses. Build:
  `gcc -O2 -c nnfind.c -o prop/nnfind.o; cd prop; g++ -O2 -o nnprop nnprop.cpp nnfind.o -I../../../../tools/cadical/src ../../../../tools/cadical/build/libcadical.a`
  Run: `./nnprop n m log.txt [symx] [extra_units.cnf]`.
- `log_to_cnf.py n m log out.cnf` — validates each logged clause from the definition, writes CNF.
  `cube_cnf.py` — same + cube units.
- `certify.sh x.cnf` — cadical with DRAT proof → drat-trim (with core) → proof xz'ed (`*.drat.xz`), logs in
  `*.cadical.out`, `*.drattrim.out`, cores `*.core`.
- `verify_colouring.py`, `verify_colouring_np.py` — independent brute force: all 2n-subsets × all perfect matchings
  of the subset filtered by the nesting definition (no Dyck/FIFO shortcut); sanity-tested to find a MONO matching
  on a random colouring.
- `core_types.py` — histogram of Dyck-word types in an UNSAT core.
- `family_cnf.py` — sub-families (e.g. only concatenations of all-crossing blocks; only matchings with max gap ≤ g).
- Certificates: `certificates/colouring_n{n}_m{3n-2}.json` (n=2..8); UNSAT CNFs+proofs:
  `out/full_n{2..6}_m{3n-1}.{cnf,drat.xz}` (n6 cnf regenerable), `out/n{2..5}_m{3n-1}.{cnf,drat.xz}`,
  `prop/lazy_n{2..7}_m{3n-1}.{cnf,drat.xz}`, `prop/cubes7/cert_cube{0..3}.{cnf,drat.xz}`,
  raw logs `prop/log_*.txt`, `prop/cubes7/log_cube*.txt`, `prop/cubes8/log_cube*.txt`.

Runtimes (wall, shared machine with load ~70–80, so CPU-time ≈ 1/3–1/6 of wall):
n=6 full: cadical 350 s wall / 58 s CPU; lazy propagator n=6 m=17: 32 s. n=7 m=20 lazy propagator (no sym copies):
1408 s; 4 cubes: 181/272/336/251 s; cube certification cadical 105–242 s, drat-trim 180–314 s.

## Surprises / conjectures suggested by data
- Extremal colourings: the solver always lands on the ordered 3-block colouring above (A|B|C of sizes n-1, n, n-1,
  red = A∪(A–B)); it is distinct from the Cockayne–Lorimer construction and genuinely uses the vertex order.
- UNSAT cores use essentially all Dyck types (n=5 full core: all 42 types, both colours). Sub-families "only
  concatenations of crossing blocks" and "max gap ≤ 3" are SAT for n=5,m=14, i.e. no simple sub-family suffices.
- Python CEGAR (complete-assignment refinement) scales badly (n=6: >80k clauses still SAT after 1000 iterations),
  whereas checking PARTIAL assignments inside the solver (IPASIR-UP) needs only 35k clauses (n=6) / 137–237k (n=7).
  Adding unit-detection (one unassigned edge) made it slower (n=6: 181 s, 130k clauses) — abandoned.

## Candidate counterexamples
None. Every m=3n-1 instance (n≤7) is UNSAT, consistent with Conj. 2.5.

## Limitations
- n=8, m=23 not finished within the 3 h budget (see state appended below). Only R(8) ≥ 23 is certified.
- For n=7 the certificate is the 4-cube split; monolithic drat-trim status appended below.
- Trust base: CaDiCaL proofs checked by drat-trim; clause validity by `log_to_cnf.py`; the symmetry unit and cube
  split are argued above (trivial). The lower bounds rely only on the brute-force verifiers.

## Final state at budget end (appended)
- n=7 monolithic certificate (`prop/lazy_n7_m20.cnf`, 236,751 clauses): cadical UNSAT in 1281 s wall; drat-trim was
  still running after >20 min and was KILLED at the budget limit (proof deleted). The n=7 certificate is therefore the
  4-cube one (`prop/cubes7/cert_cube{0..3}.cnf` + `.drat.xz`, all `s VERIFIED`).
- n=8, m=23, 16 cubes = sign patterns of edges (1,2),(22,23),(2,3),(21,22) (vars 1,253,23,251), cube k listed in
  `prop/cubes8/cube{k}.cnf`, unit "(1,23) red" always present:
  * cube 3: propagator UNSAT (280 s, 90,822 clauses) AND DRAT-verified (`prop/cubes8/cert_cube3.*`).
  * cube 2: logged clauses (545k) + units: plain cadical UNSAT (460 s); drat-trim killed before finishing
    (the propagator's own result line was lost to a script-overwrite bug, but the plain-cadical UNSAT on the
    validated log CNF stands as an uncertified UNSAT).
  * cubes 12, 13, 14: propagator UNSAT (261 s / 1375 s / 1901 s), not DRAT-certified.
  * cubes 0, 1, 4, 15: killed while running (0,1 after ~33 min); cubes 5–11: never started.
  So 5/16 cubes of R(8) ≤ 23 are UNSAT (1 certified). No SAT cube seen. Estimated remaining cost: ~10–20 core-hours
  with this method (cube times vary 4–60+ min). Logs in `prop/cubes8/log_cube*.txt.xz` can seed a restart.
