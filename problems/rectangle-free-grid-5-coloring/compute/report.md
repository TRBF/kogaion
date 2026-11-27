# Computation report — rectangle-free 5-colourings (saved by orchestrator from computer-agent hand-back; orchestrator independently re-verified the 4 grids with a fresh checker: 0 monochromatic rectangles each)

## Settled: 4 of 20 open cells are 5-COLOURABLE (explicit certificates in solutions/)
| cell | certificate | how found |
|---|---|---|
| 11×36 | solutions/grid_11x36.txt | CaDiCaL plain CNF; Kissat confirmed |
| 11×37 | solutions/grid_11x37.txt | tabu search (<1 s); CaDiCaL found another |
| 11×38 | solutions/grid_11x38.txt | tabu search; reproduced with other seeds/solvers; uses 271/275 slots |
| 12×36 | solutions/grid_12x36.txt | Kissat (4 s) under imposed Z_12 symmetry: rows one 12-cycle, columns three 12-cycles, colours permuted by σ=(0 1 2 3)(4); generated from row 0 = 310242343100144121103433130241420220 via colour(i,12b+t)=σ^i(colour(0,12b+(t−i mod 12))); construct_12x36.py rebuilds it; column colour counts (3,3,2,2,2), row counts (8,7,7,7,7); 324/330 slots |
Checked by two separately written checkers (verify.py, verify2.py) + orchestrator's own.

## Frontier consequences (claimed; counting bounds re-derived in counting_bounds.py)
- Row 12 exact: 12×36 colourable, 12×37 excluded by counting ⇒ max width for 12 rows = 36.
- New OBS_5 members: G_{12,37}, G_{13,36} (all proper subgrids colourable via 12×36, 11×37, known 13×35).
- Row 11: max width 38 or 39 (11×39 unresolved).

## Unresolved
11×39 (tabu reaches 1 rectangle; many symmetric ansätze UNSAT; direct SAT timeouts ≤60 min; exact Zarankiewicz z(11,39)=86 attainable per colour so counting can't exclude); 16–20×31, 16×32/33, 17×32 (local search can't even recover 16×30; ~200 symmetric ansätze UNSAT); 26×26–27×29 (cheap sweep only).
No UNSAT certificate for any full cell. One false UNSAT (shared auxiliary variables in two cardinality encodings) was caught and discarded.

## Files
solutions/, verify.py, verify2.py, construct_12x36.py, counting_bounds.py/.out, gen_cnf.py, gen_cnf_rc.py, gen_tight.py, gen_sym.py, gen_card.py, add_row0.py, case_11.py, main_case_11x39.py, gen_pg23.py, mk_list.py, sym_batch.sh, ls/tabu.c, ls/tabu2.c, ls/swap.c, sym/batch_log.txt, runs/, ls/logs/. CNFs deleted (disk); regenerate from scripts.
