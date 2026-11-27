#!/usr/bin/env python3
"""Re-derive the 12x36 colouring from its Z_12 symmetry (a compact description), and print it.
Symmetry used (found by SAT, sym/z12a_12x36.out):  g: row i -> i+1 mod 12; column 12b+t -> 12b+(t+1 mod 12)
(three column orbits b=0,1,2); colour k -> sigma(k), sigma = (0 1 2 3)(4).
Hence colour(i,12b+t) = sigma^i( colour(0, 12b + (t-i mod 12)) ): the whole grid is determined by row 0... no:
it is determined by the orbit representatives  colour(0, 12b+t)  for t in 0..11 (row 0), via
colour(i, 12b+t) = sigma^i(colour(0, 12b+((t-i) mod 12))).  The script checks this against the stored grid."""
import sys
g = [l.strip() for l in open(sys.argv[1] if len(sys.argv) > 1 else 'solutions/grid_12x36.txt') if l.strip()]
sigma = [1, 2, 3, 0, 4]
def sp(k, e):
    for _ in range(e % 4): k = sigma[k]
    return k
row0 = [int(c) for c in g[0]]
rec = [[sp(row0[12*b + ((t - i) % 12)], i) for b in range(3) for t in range(12)] for i in range(12)]
ok = all(''.join(map(str, rec[i])) == g[i] for i in range(12))
print('row 0 (generator):', g[0]); print('reconstruction from row 0 + symmetry matches stored grid:', ok)
