#!/usr/bin/env python3
"""Cross-check: for groups done both via ctbllib Maxes (phase 1, out/b*.txt) and via
ClassicalMaximals + explicit fusion (phase 3, out/c*.txt), compare the multisets of (index, delta, verdict)."""
import re, glob
from fractions import Fraction
from collections import Counter
p1 = {}
cur = None
for f in sorted(glob.glob('out/b[0-9].txt')):
    for line in open(f):
        if line.startswith('GROUP'): cur = line.split()[1]; p1[cur] = []
        elif line.startswith('  MAX'):
            m = re.search(r'index=(\d+) delta=(\S+) .*VERDICT=(\w+)', line)
            p1[cur].append((int(m[1]), Fraction(m[2]), m[3]))
p3 = {}
for f in sorted(glob.glob('out/c[0-9]*.txt')) + glob.glob('out/cx*.txt'):
    for line in open(f):
        if line.startswith('GROUP'): cur = line.split()[1]; p3.setdefault(cur, []); 
        elif line.startswith('  REP') and 'cand' in line and 'VERDICT' in line and 'CONSERVATIVE' not in line:
            m = re.search(r'index=(\d+) delta=(\S+) .*VERDICT=(\w+)', line)
            p3[cur].append((int(m[1]), Fraction(m[2]), m[3]))
        elif line.startswith('ENDGROUP'): p3[cur + '#done'] = True
for g in sorted(set(p1) & set(p3)):
    a, b = Counter(p1[g]), Counter(p3[g])
    done = p3.get(g + '#done', False)
    if a == b: st = 'IDENTICAL'
    elif set(b) <= set(a) and not done: st = 'consistent so far (phase 3 incomplete)'
    elif set(a) == set(b): st = 'same (index,delta) set, different multiplicities (ctbllib Maxes up to Aut?)'
    else: st = 'DIFFERENT: only ctbllib %s ; only ClassicalMaximals %s' % (sorted(set(a)-set(b)), sorted(set(b)-set(a)))
    print(f'{g}: ctbllib {len(p1[g])} maxes, ClassicalMaximals {len(p3[g])} pi-candidates -> {st}')
