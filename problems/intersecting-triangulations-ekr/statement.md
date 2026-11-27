# intersecting-triangulations-ekr

**Slug:** `intersecting-triangulations-ekr`  
**Source:** Gil Kalai, 'Intersecting family of triangulations', MathOverflow Q114646, 2012-11-27, score 57. https://mathoverflow.net/q/114646  
**Source type:** MO question 114646

## Exact statement (verbatim from source, as recorded by scout)

Let $\cal T_n$ be the family of all triangulations on an $n$-gon using $(n-3)$ non-intersecting diagonals. The number of triangulations in $\cal T_n$ is $C_{n-2}$ the $(n-2)$th Catalan number. Let $\cal S \subset \cal T_n$ be a subfamily of triangulations with the property that every two triangulations of $\cal S$ have a common diagonal.

Problem: Show that $|\cal S| \le |\cal T_{n-1}|$.

## Notability evidence
Posed independently by Gil Kalai and Karen Meagher; MO score 57; follow-up papers: Olarte–Santos–Spreer–Stump 'The EKR property for flag pure simplicial complexes without boundary' (arXiv 1710.02518); Molnar–Pohoata–Zheng–Zhu 'A Lovász–Kneser theorem for triangulations' (arXiv 2510.27689, 2025); 'Some results on intersecting families of triangulations' (arXiv 2610.39116, 2026).

## Known partial results (per scout)
Zaimi's polytope generalization refuted (Bruno le Floch). Santos's flag-simplicial-polytope intermediate conjecture open. 2025: the Kneser graph of triangulations of a convex n-gon has chromatic number n-2 (Molnar–Pohoata–Zheng–Zhu). 2026 (arXiv 2610.39116): conjecture verified for families in which any two triangulations intersect on a chord from some fixed point; asymptotic bounds.

## Last known status (per scout, 2026-11-27T14:58:09+00:00)
Open in general as of Oct 2026 (arXiv 2610.39116 says the conjecture remains open).

## Tractability notes (per scout)
Finite for each n: max clique / max intersecting family in a graph on C_{n-2} vertices (n=10: 1430, n=12: 16796, n=13: 58786) — exact ILP/clique with symmetry (dihedral group) is feasible for small n; a counterexample at small n would settle it. Positive proof may yield to shifting/kernel or Hoffman-type spectral bounds on the 'disjointness graph'.

## Scores (orchestrator, initial)
N = 3, T = 0.25
