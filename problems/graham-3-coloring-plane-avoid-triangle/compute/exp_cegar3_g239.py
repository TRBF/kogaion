"""3-colour CEGAR in K = Q(sqrt-3, sqrt-239) (no conj-invariant prime of norm < 23,
K/K+ unramified at finite primes) for the flat triangle T=(0,1,7/9+sqrt(-3)/9)
(sides 1, 0.801, 0.294; 2-Ramsey witness found by two_colour_search).
Seeds: T, 6th roots of unity, rotations alpha/conj(alpha) for alpha in
{(1+s)/2, (11+s)/2, (31+s)/2}, s = sqrt-239 (norms 60, 90, 300 -> valuations at 2,3,5)."""
import sys, math, numpy as np, os
from cegar import run
mode = sys.argv[1]; Rmax = float(sys.argv[2]); maxpts = int(sys.argv[3])
z = complex(float(os.environ.get("ZX", 7/9)), float(os.environ.get("ZY", 1/9)) * math.sqrt(3))
om = complex(-0.5, math.sqrt(3) / 2)
seeds = [0j, 1 + 0j, z] + [om ** j for j in range(6)]
for X in (1, 11, 31):
    a = complex(X / 2, math.sqrt(239) / 2); u = a / a.conjugate()
    seeds += [u, u.conjugate(), -u, -u.conjugate()]
pts, E, st, hist = run(z, k=3, seed_pts=seeds, rounds=200, batch=int(os.environ.get("BATCH", 300)), maxpts=maxpts, Rmax=Rmax, mode=mode, log=os.environ.get("LOG"))
print('final', st, len(pts), len(E))
np.save(sys.argv[4] if len(sys.argv) > 4 else f'cegar3_g239_{mode}.npy', pts)
