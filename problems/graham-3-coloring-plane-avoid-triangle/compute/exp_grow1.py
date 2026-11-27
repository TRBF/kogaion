import sys, time, numpy as np
from fractions import Fraction as F
from qfield import K, tri_from_sides2
from grow import Tri, grow, exact_copies, candidates
from core import solve, prune_degree
s1, s2 = sys.argv[1], sys.argv[2]
d, z = tri_from_sides2(s1, s2)
Kf = K(d); T = Tri(Kf, z)
print('d=',d,'z=',z,'sides',T.float_sides(), flush=True)
pts = list(T.V)
ms = [int(x) for x in sys.argv[3].split(',')]
cap = int(sys.argv[4]) if len(sys.argv)>4 else 3000
for r, m in enumerate(ms):
    t=time.time()
    cpts = np.array([Kf.c(p) for p in pts])
    cnt = candidates(Kf, T, pts, cpts)
    best = [p for p, c in cnt.most_common() if c >= m][:cap]
    pts.extend(best)
    E = exact_copies(Kf, T, pts)
    kv, Ep = prune_degree(len(pts), E, 3)
    st,_ = solve(len(kv), Ep, 3, timeout=120) if len(Ep) else ('SAT',None)
    st2,_ = solve(len(pts), E, 2, timeout=60) if len(E) else ('SAT',None)
    print(f'round {r} m={m}: pts={len(pts)} edges={len(E)} core3={len(kv)}/{len(Ep)} 3col={st} 2col={st2} maxcand={cnt.most_common(1)[0][1] if cnt else 0} t={time.time()-t:.1f}', flush=True)
