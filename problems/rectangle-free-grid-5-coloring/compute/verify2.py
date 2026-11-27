#!/usr/bin/env python3
"""Second independent checker (linear algebra): for each colour k, with A_k the 0/1
indicator matrix (rows x cols), the grid is rectangle-free iff every off-diagonal entry of
A_k A_k^T is <= 1 (two rows share at most one column of colour k).  Pure Python ints."""
import sys
rows = [l.strip() for l in open(sys.argv[1]) if l.strip()]
n, m = len(rows), len(rows[0]); cols = sorted(set(''.join(rows)))
ok = len(cols) <= 5 and all(len(r) == m for r in rows)
for k in cols:
    masks = [sum(1 << j for j, ch in enumerate(r) if ch == k) for r in rows]
    for a in range(n):
        for b in range(a + 1, n):
            if bin(masks[a] & masks[b]).count('1') > 1:
                ok = False; print('violation colour', k, 'rows', a, b)
print(('VALID' if ok else 'INVALID'), f'{n}x{m}', 'colours used:', len(cols))
