#!/usr/bin/env python3
"""decode.py n m C solver_output > grid.txt"""
import sys
n, m, C = map(int, sys.argv[1:4]); vals = set()
for line in open(sys.argv[4]):
    if line.startswith('v'):
        vals.update(int(t) for t in line.split()[1:] if int(t) > 0)
for i in range(n):
    row = []
    for j in range(m):
        ks = [k for k in range(C) if 1 + (i*m+j)*C + k in vals]
        row.append(str(ks[0]))
    print(''.join(row))
