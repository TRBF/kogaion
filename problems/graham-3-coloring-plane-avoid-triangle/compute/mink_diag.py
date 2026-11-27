import sys, time, numpy as np, re
from mink import *
from core import graph_3col, forced_pairs
field=sys.argv[1]; J=int(sys.argv[2]); k=int(sys.argv[3]); zspec=sys.argv[4]
K, om, rhos = field_setup(field)
m = re.fullmatch(r'(1\+)?o(\d)r(-?\d)', zspec)
z = K.mul(powr(K, om, int(m.group(2))), powr(K, rhos[0], int(m.group(3))))
if m.group(1): z = K.add(K.one(), z)
zc = K.c(z)
U = unit_set(K, om, rhos, J); den, Uint = to_int(list(U)); basis = np.array(K.basis_c)/den
S = sumset(Uint, k); pts = S @ basis
E = find_copies(pts, zc); kv, Ep = prune_degree(len(pts), E, 3)
print('pts', len(pts), 'edges', len(E), 'core', len(kv), flush=True)
for ell in sorted({1.0, abs(zc), abs(1-zc)}):
    print(' distance graph', round(ell,4), graph_3col(pts, ell, 3, 60), flush=True)
t=time.time()
r = forced_pairs(len(kv), Ep, 3, nsol=30)
print('forced eq', len(r[0]), 'forced neq', len(r[1]), 'cands', r[2], r[3], 't', time.time()-t)
if r[1]:
    P = pts[kv]
    print('neq distances', sorted({round(abs(P[a]-P[b]),6) for a,b in r[1]})[:20])
if r[0]:
    P = pts[kv]
    print('eq distances', sorted({round(abs(P[a]-P[b]),6) for a,b in r[0]})[:20])
