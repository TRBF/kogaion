# Computation report — n = 195 (saved by orchestrator from computer-agent hand-back)

**Outcome: n = 195 NOT decided.** No 195-colouring found; no obstruction found.

## Key facts
- Cyclic-logarithm (group) colouring for 195: none (exhaustive, 2,356,907 nodes; two independent searches agree). Sanity: 194, 196, 204 have one; 205, 208, 211 do not; fiber3 re-finds Z_104×Z_2 for 208.
- Interval SAT I(195,N): SAT and checked for N = 250..1500 (N=1500: 1106 vertices, 1.4M vars, 3.8M clauses, 1976 s). Calibration: I(205,1000) and I(211,1000) are ALSO SAT although 205, 211 are known NOT colourable ⇒ finite intervals of reachable size cannot decide 195.
- SAT colourings are far from multiplicative; ansatz c(qx)=σ_q(c(x)) is useless (would force a regular abelian group of order 195, i.e. cyclic, excluded).
- Periodic colourings (homomorphism Z^44 → finite abelian G of order 195k, injective on T = exponent vectors of 1..195, A = φ(T) tiles G). Single-prime k = p^α reduction (agent's own argument, UNREFEREED, uses Tijdeman dilation + vanishing sums of p-power roots of unity are rotated p-gons): reduces to box tilings of Z_{p^a} × Z_{195/p}. Exhaustively excluded: Z_9×Z_65 (a=2), Z_25×Z_39 (a=2), Z_27×Z_65 (a=3). Reproduced Wang–Wang Lemma 4.2(i) for 205 (Z_125×Z_41: none).
- Level-free test: ~102M p-to-1 maps examined (partial), 0 with p-torsion in Z^44/D(v). Conjecture: no p-to-1 map has p-torsion ⇒ no periodic colouring with quotient of order 195·p^α.
- Why Wang–Wang breaks at 195 = 3·5·13: vanishing sums of 195 roots of unity need not be unions of complete polygons (e.g. (Σζ_3^i)(Σζ_5^j) + Σζ_13^l = 0), so their factorisation step has no analogue.

## Not covered
Two-/three-prime complement sizes; all non-periodic colourings.

## Files
fibersearch.c, fiber2*.c, fiber3.c, fiber4.c, crosscheck.sh, levelfree*.c, launch_levelfree.sh, analyze_v.py, gen_interval.c, run_interval.sh, interval_sat.py, check_interval.py, gen_table.py, check_table.py, cnf/*.colouring.json.gz, logs *.out/*.log.
