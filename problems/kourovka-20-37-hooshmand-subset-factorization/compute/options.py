#!/usr/bin/env python
"""List (H,K,orientation) options for the double-coset method with heuristic log10 E. usage: options.py group.json a [top]"""
import json, sys, math
from math import lgamma, log
D = json.loads(open(sys.argv[1]).read().replace("\\\n", "")); n = D['order']; a = int(sys.argv[2]); b = n // a
top = int(sys.argv[3]) if len(sys.argv) > 3 else 15
subs = [dict(order=1, desc='1')] + D['subgroups']
lc = lambda n, k: lgamma(n + 1) - lgamma(k + 1) - lgamma(n - k + 1)
P = []
for sw in (0, 1):
    aa, bb = (b, a) if sw else (a, b)
    for H in subs:
        if aa % H['order']: continue
        for K in subs:
            if bb % K['order'] or math.gcd(H['order'], K['order']) != 1: continue
            N = n // (H['order'] * K['order']); nx, ny = aa // H['order'], bb // K['order']; nc = n // K['order']
            if nx > 1 and ny > 1:
                lE = (lc(nc, ny) + lgamma(N + 1) - ny * lgamma(nx + 1) - ny * lc(N, nx)) / log(10)
                P.append((round(lE, 1), N, nx, ny, nc, sw, H['order'], K['order']))
P = sorted(set(P), reverse=True)
print(D['name'], a, b)
for p in P[:top]: print(p)
