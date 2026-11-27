# Computation report — Graham P58 (saved by orchestrator from computer-agent hand-back)

**Outcome: no finite point set with χ(H_T(P)) ≥ 4 found for any triangle T.** All 3-colour SAT instances satisfiable (largest: 10,984 points, 89,608 copies, T=(1,.9085,.126) in Q(√-3,√-239); Kissat 1080 s).

## Residue colouring lemma (checked computationally, proof sketch in hand-back)
K = coordinate field closed under conjugation, 𝔭 a prime of K with all rotations used by copies of T of 𝔭-valuation 0 (automatic if 𝔭 fixed by conjugation). Colouring each point by a fixed 𝔭-adic digit sends every copy of T to residues (d, d+β, d+β′), not all equal.
Consequences: norm(𝔭) ≤ 3 ⇒ T-free 3-colouring for every T; norm 4/5 with equal 𝔭-valuations of squared sides ⇒ T-free colouring; ramified 𝔭 ⇒ hypergraph on F_p, 3-colourable for all 5 ≤ p < 100.
Necessary conditions for a P58 counterexample: no conjugation-fixed prime of norm ≤ 3; K/K⁺ unramified at small primes ⇒ [K:Q] ≥ 4; every small prime moved by some rotation; each side-length distance graph already ≥ 4-chromatic; all Galois-conjugate shapes hard. Candidate fields: Q(√-3,√-239), Q(√-79,√-83), Q(√-29,√-103).

## 2-colour certificates (χ ≥ 3): new 2-Ramsey triangle instances (relevant to Erdős #173, not P58)
Fully certified (exact SSS congruence in Q(√-3), 3 solvers UNSAT, DRAT verified, independent checker):
- z = 7/9+√-3/9, sides (1, .801, .294): 227 points / 613 copies (witness2_z7_9.*)
- z = 19/21+√-3/21, sides (1, .9085, .126): 432 points / 1249 copies
- z = 20/21+√-3/7, sides (1, .984, .252): 323 points / 925 copies
Exact + 2 solvers, not minimised: z = 9/11+√-3/11 (1932 points). Float-only: two more.
Short sides are √7 × rational (norm-7 Eisenstein integer 2+√-3). Novelty vs EGMRSS / Jelínek et al. / Rauch-Müller–Sagdeev families NOT checked.

## Other
Exact greedy closures, O_K lattices, Z[ζ_n], Heule-style Minkowski sums: all 3-colourable (mostly periodically via residues). Forced-pair search (would give disproof via Moser spindle): none found in 685-point Moser-field set.
Periodic strip colourings: 3-colourable for shapes (1,a,b) with a ≥ 0.55 and nearly-isosceles narrow down to a≈0.25; flat region a ≲ 0.5, b < 0.95 uncoloured (matches Mundinger et al.).

## Most promising direction
Dense sets in obstruction-free quartic fields, built by gluing the certified 2-Ramsey gadgets; or find a forced-different pair in a T-free 3-colouring. Density-vs-algebra tension is the core difficulty.

## Files
core.py, qfield.py, mq.py, grow.py, qlat.py, cyclo.py, mink.py, cegar.py, two_colour_search.py, exact_verify.py, check_witness.py, field_screen.py, residue_patterns.py, verify_*.py, periodic_colourings.py, out_*.txt, witness2_*.json/.cnf/.drat.gz, hard3_flat40.cnf.gz.
