#!/usr/bin/env python3
"""Independent checker: reads a grid file (one row per line, symbols = colours),
checks there are <= C distinct symbols and no monochromatic axis-parallel rectangle.
Uses column-pair bitset method (different from the CNF clause enumeration)."""
import sys
rows = [l.strip() for l in open(sys.argv[1]) if l.strip()]
C = int(sys.argv[2]) if len(sys.argv) > 2 else 5
n, m = len(rows), len(rows[0])
assert all(len(r) == m for r in rows), "ragged"
syms = sorted(set(''.join(rows)))
assert len(syms) <= C, f"too many colours {syms}"
seen = {}
for r, row in enumerate(rows):
    for j1 in range(m):
        for j2 in range(j1+1, m):
            if row[j1] == row[j2]:
                key = (row[j1], j1, j2)
                if key in seen:
                    print(f"RECTANGLE: colour {row[j1]} rows {seen[key]},{r} cols {j1},{j2}"); sys.exit(1)
                seen[key] = r
print(f"OK: {n}x{m} grid, {len(syms)} colours, rectangle-free")
