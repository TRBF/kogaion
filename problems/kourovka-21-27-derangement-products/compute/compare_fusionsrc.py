#!/usr/bin/env python3
"""Compare ctbllib fusion-source permutation characters (out/fusionsrc_check.txt) with phase-3 results."""
import re, glob
from fractions import Fraction
p3 = {}
cur = None
for f in sorted(glob.glob('out/c[0-9]*.txt')) + glob.glob('out/cx*.txt'):
    for line in open(f):
        if line.startswith('GROUP'): cur = line.split()[1]; p3.setdefault(cur, set())
        elif line.startswith('  REP') and 'cand' in line and 'VERDICT' in line and 'CONSERVATIVE' not in line:
            m = re.search(r'index=(\d+) delta=(\S+)', line); p3[cur].add((int(m[1]), Fraction(m[2])))
for line in open('out/fusionsrc_check.txt'):
    g, h, rest = [x.strip() for x in line.split('|')]
    m = re.search(r'index=(\d+) delta=(\S+)', rest); key = (int(m[1]), Fraction(m[2]))
    if g not in p3: st = 'group not in phase 3'
    elif key in p3[g]: st = 'MATCHES a phase-3 maximal'
    elif any(k[0] == key[0] for k in p3[g]): st = 'SAME INDEX BUT DIFFERENT delta  <-- check'
    else: st = 'index not among phase-3 maxima (H not maximal in G, or phase 3 incomplete)'
    print(f'{g} | {h} | index {key[0]} | {st}')
