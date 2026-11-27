"""Forced-pair analysis (3 colours) on a saved point set: pairs (p,q) whose colours
are equal (resp. different) in EVERY T-free 3-colouring.  A forced-different pair
at distance delta would give a disproof (glue copies onto a delta-scaled Moser
spindle); a forced-equal pair would also give a disproof (all delta-pairs equal
=> constant colouring)."""
import sys, numpy as np, math, time
from core import find_copies, prune_degree, forced_pairs
pts = np.load(sys.argv[1]); z = complex(sys.argv[2])
nsol = int(sys.argv[3]) if len(sys.argv) > 3 else 40
E = find_copies(pts, z)
kv, Ep = prune_degree(len(pts), E, 3)
print('points', len(pts), 'copies', len(E), '3-core', len(kv), flush=True)
t = time.time()
r = forced_pairs(len(kv), Ep, 3, nsol=nsol, maxq=20000)
if r is None:
    print('UNSAT'); sys.exit()
feq, fneq, nce, ncn = r
print(f'candidates after {nsol} samples: eq {nce}, neq {ncn}; forced eq {len(feq)}, forced neq {len(fneq)}; t={time.time()-t:.1f}')
P = pts[kv]
for name, L in (('eq', feq), ('neq', fneq)):
    if L:
        print(name, 'distances:', sorted({round(abs(P[a] - P[b]), 6) for a, b in L})[:30])
