# Numerical checks (finite samples; not part of the proof)
`check_inequalities.py` (needs numpy; takes a few minutes). Results of the 2026-12-01 run:
- 300,000 random states, n = 2..7, delta in [0.01, 10], eps in [0.01, 0.99] (also outside the legal range): minimum slack of the five inequalities used in Steps 1-3 was >= -1e-9 (worst about -6e-14, rounding).
- All digraphs on n <= 4 vertices with vertex 0 a source and edge 0 -> 1, four (delta, eps) pairs, three random starts each: 3180 runs to T = 300, source activity below 1e-3 in all.
- An earlier, separate run (script not kept): 400 random CTLNs, n = 3..8, T = 200, source activity below 1e-4 in all.
Regenerate: `.venv/bin/python problems/ctln-proper-sources-die/compute/check_inequalities.py`.
