# Relation-pattern certificate extended to |A| = 8, 9 (saved by orchestrator from computer-agent hand-back)

**Result:** every closed, consistent relation pattern on n = 8 and n = 9 points has a good cycle ⇒ Sun's conjecture holds for |A| = 8 and 9 in every finite abelian group of odd order (computer-assisted).

Definitions: relation = e_a+e_b−e_c−e_d for disjoint edges; pattern closed under Z[1/2]-span; consistent = no e_i−e_j in span; cycle C good for P iff rel(C) ∩ P = ∅.

**(M) Monotonicity:** P ⊆ P' ⇒ every cycle good for P' is good for P; so maximal patterns suffice (all checked anyway).
**(R) Realisability:** every closed consistent pattern is realised by a set in a finite abelian group of odd order (M = Z[1/2]^n / span(P) ≅ Z[1/2]^f ⊕ T, T odd; map free part to Z_p^f, p large). Carried out explicitly for every orbit n ≤ 9 (realise.py). Hence the pattern family = realisable patterns exactly, and extremal counts below are exact over all n-sets in all odd-order abelian groups.

| n | orbits | labelled | maximal orbits | no-good-cycle | min #good |
|---|---|---|---|---|---|
| 4 | 2 | 4 | 1 | 0 | 1 |
| 5 | 6 | 162 | 2 | 0 | 2 |
| 6 | 28 | 8,901 | 7 | 0 | 1 |
| 7 | 250 | 942,909 | 41 | 0 | 18 |
| 8 | 5,096 | 191,158,283 | 882 | 0 | 6 |
| 9 | 212,775 | 75,828,487,475 | 46,215 | 0 | 180 |

Extremal (fewest good cycles): n=6: Z_7∖{pt} (1); n=7: Z_9∖{4,7} (18); n=8: Z_3^2∖{pt} (6, unique orbit); n=9: Z_9 (180, unique). Hardest sets are near-cosets.
Maximal patterns: lattice rank n−1 or n−2; largest |T| = 5, 11, 19, 33, 61 for n = 5..9.

**Cross-checks:** indep_bfs.py (independent enumeration: SNF realisation + nauty) matches enum.c orbit-by-orbit for n ≤ 8; realise.py good-cycle counts agree n ≤ 8 and for n=9 low-count orbits; bf.c brute force over all subsets containing 0 of Z_m (odd m ≤ 27 for n=8; ≤ 23 for n=9), Z_3×Z_7, Z_3×Z_9, Z_5^2, Z_3^3: 0 missing patterns, 0 count mismatches; n=9 child-completeness check on ~77% of orbits: 0 missing.
**Limitation:** n=9 completeness rests on enum.c + partial independent child check; no full independent n=9 enumeration yet. n=10 (~1e7 orbits) needs canonical augmentation + dedicated machine.

Files: enum.c, bf.c, realise.py, indep_bfs.py, check_children*.py, extremal.py, maxstats.py, run_bf.sh, commands.txt, out_n{4..8}.orbits.txt, out_n9.orbits.txt.xz, logs.
