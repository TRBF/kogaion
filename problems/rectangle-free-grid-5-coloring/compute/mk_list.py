#!/usr/bin/env python3
"""Make list of cyclic-symmetry ansatz instances for gen_sym.py:  mk_list.py n m N1,N2,... > list"""
import sys, itertools
n, m = int(sys.argv[1]), int(sys.argv[2]); Ns = list(map(int, sys.argv[3].split(',')))
# colour perm representatives by cycle type
reps = {(1,1,1,1,1):'0,1,2,3,4',(2,1,1,1):'1,0,2,3,4',(2,2,1):'1,0,3,2,4',(3,1,1):'1,2,0,3,4',
        (3,2):'1,2,0,4,3',(4,1):'1,2,3,0,4',(5,):'1,2,3,4,0'}
from math import lcm
def decomp(total, N):
    divs = sorted([d for d in range(2, N+1) if N % d == 0], reverse=True)
    out = []; rem = total
    for d in divs:
        while rem >= d: out.append(d); rem -= d
    return out  # remainder fixed
def decomp_full(total, N):  # only N-cycles, rest fixed
    return [N]*(total//N)
seen = set()
for N in Ns:
    for rows in {tuple(decomp(n, N)), tuple(decomp_full(n, N))}:
        for cols in {tuple(decomp(m, N)), tuple(decomp_full(m, N))}:
            if not rows or not cols: continue
            if lcm(*rows) != N and lcm(*cols) != N: continue
            for ct, cp in reps.items():
                if N % lcm(*ct) != 0: continue
                key = (rows, cols, ct)
                if key in seen: continue
                seen.add(key)
                name = f"N{N}_r{'-'.join(map(str,rows))}_c{'-'.join(map(str,cols))}_k{''.join(map(str,ct))}_{n}x{m}"
                print(f"{name}|{n} {m} --rows {','.join(map(str,rows))} --cols {','.join(map(str,cols))} --colperm {cp}")
