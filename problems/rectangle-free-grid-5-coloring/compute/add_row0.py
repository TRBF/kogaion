#!/usr/bin/env python3
"""Append unit clauses fixing row 0 = 0^a 1^b 2^c 3^d 4^e (composition given) to a gen_tight/gen_cnf CNF
(valid as a case split under the lex-leader symmetry breaking: row 0 sorted with nonincreasing counts)."""
import sys
inp, m, comp, out = sys.argv[1], int(sys.argv[2]), list(map(int, sys.argv[3].split(','))), sys.argv[4]
C = 5; lines = open(inp).read().split('\n', 1); hdr = lines[0].split(); nv, nc = int(hdr[2]), int(hdr[3])
units = []; j = 0
for k, c in enumerate(comp):
    for _ in range(c): units.append(1 + (0*m + j)*C + k); j += 1
assert j == m
with open(out, 'w') as f:
    f.write(f"p cnf {nv} {nc + len(units)}\n"); f.write(lines[1])
    if not lines[1].endswith('\n'): f.write('\n')
    f.write(''.join(f"{u} 0\n" for u in units))
