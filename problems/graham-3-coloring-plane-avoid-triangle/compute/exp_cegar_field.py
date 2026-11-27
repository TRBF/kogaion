"""CEGAR growth in a chosen CM field: T = (0,1,z) with z = x + y*sqrt(-d0);
seeds = T plus unit vectors alpha/conj(alpha) from Q(sqrt-d) for d in dlist."""
import sys, math, numpy as np, json, time
from fractions import Fraction as F
from cegar import run
x = F(sys.argv[1]); y = F(sys.argv[2]); d0 = int(sys.argv[3])
dlist = [int(t) for t in sys.argv[4].split(',')]
nrot = int(sys.argv[5]); k = int(sys.argv[6]); rounds = int(sys.argv[7]); batch = int(sys.argv[8]); maxpts = int(sys.argv[9])
z = complex(float(x), float(y) * math.sqrt(d0))
s = sorted([1, abs(z), abs(1 - z)]); print('z', z, 'shape', [round(t / s[2], 4) for t in s], 'k', k, flush=True)
seeds = [0j, 1 + 0j, z]
for d in dlist:
    us = []
    for X in range(1, 60):
        for Y in range(1, 4):
            if d % 4 == 3 and (X - Y) % 2 == 0:
                a = complex(X / 2, Y / 2 * math.sqrt(d))
            elif d % 4 != 3:
                a = complex(X, Y * math.sqrt(d))
            else:
                continue
            nrm = abs(a) ** 2
            us.append((nrm, a / a.conjugate()))
    us.sort(key=lambda t: t[0])
    for _, u in us[:nrot]:
        seeds += [u, u.conjugate()]
import os
Rmax = float(os.environ.get('RMAX', 'inf')); mode = os.environ.get('MODE', 'blocked')
pts, E, st, hist = run(z, k=k, seed_pts=seeds, rounds=rounds, batch=batch, maxpts=maxpts, Rmax=None if Rmax == float('inf') else Rmax, mode=mode)
print('final', st, len(pts), len(E))
np.save(sys.argv[10] if len(sys.argv) > 10 else 'cegar_last_pts.npy', pts)
