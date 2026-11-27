#!/usr/bin/env python3
"""Check that every phase-2 (AtlasRep / explicit P1) permutation character appears among phase-3 results."""
import re, glob
from fractions import Fraction
p3 = {}
cur = None
for f in sorted(glob.glob('out/c[0-9]*.txt')) + glob.glob('out/cx*.txt'):
    for line in open(f):
        if line.startswith('GROUP'): cur = line.split()[1]; p3.setdefault(cur, set())
        elif line.startswith('  REP') and 'VERDICT' in line and 'CONSERVATIVE' not in line:
            m = re.search(r'index=(\d+) delta=(\S+)', line); p3[cur].add((int(m[1]), Fraction(m[2])))
for f in sorted(glob.glob('out/p2?.txt')):
    for line in open(f):
        if 'cand1 index' not in line: continue
        g = line.split()[1]
        m = re.search(r'index=(\d+) delta=(\S+)', line); key = (int(m[1]), Fraction(m[2]))
        lab = line.split(' cand1')[0].strip()
        st = 'no phase-3 run' if g not in p3 else ('MATCHES phase 3' if key in p3[g] else 'NOT FOUND in phase 3 <-- check')
        print(f'{lab} | index {key[0]} | {st}')
