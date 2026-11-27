"""Dump the 3-colouring CNF of a saved CEGAR point set (after peeling) and try
other solvers with a wall-clock limit (separate processes)."""
import sys, numpy as np, math, subprocess, time
from core import find_copies, prune_degree, cnf_colouring
pts = np.load(sys.argv[1]); z = complex(sys.argv[2]); out = sys.argv[3]
E = find_copies(pts, z); kv, Ep = prune_degree(len(pts), E, 3)
cls = cnf_colouring(len(kv), Ep, 3)
with open(out, 'w') as f:
    f.write(f'p cnf {3*len(kv)} {len(cls)}\n')
    for c in cls: f.write(' '.join(map(str, c)) + ' 0\n')
np.save(out.replace('.cnf', '_pts.npy'), pts)
print('points', len(pts), 'copies', len(E), 'core', len(kv), 'core copies', len(Ep), 'clauses', len(cls))
