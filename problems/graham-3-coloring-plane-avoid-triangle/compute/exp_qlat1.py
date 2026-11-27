import sys, time, math, numpy as np
from fractions import Fraction as F
from qlat import OK, gens, periodic_test, patch
from core import solve, prune_degree
d = int(sys.argv[1]); a = F(sys.argv[2]); b = F(sys.argv[3])
nmax = int(sys.argv[4]); Rs = [float(x) for x in sys.argv[5].split(',')]
Ok = OK(d); z = Ok.from_ab(a, b)
if len(sys.argv) > 6: z = (F(int(sys.argv[2])), F(int(sys.argv[3]))); a = z[0] + z[1] / 2; b = z[1] / 2
zc = complex(a, float(b) * math.sqrt(d))
s = sorted([1, abs(zc), abs(1 - zc)]); print('d',d,'z',a,b,'shape(norm longest=1)', [round(x / s[2], 4) for x in s], flush=True)
best = sorted(((len(gens(Ok, z, n)), n) for n in range(1, nmax + 1)), reverse=True)[:4]
print('best n by #generators:', best, flush=True)
for ng, n in best[:2]:
    G = gens(Ok, z, n)
    per = []
    for m in [2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 14, 16, 18, 20, 24]:
        st = periodic_test(G, m, timeout=20); per.append(f'{m}:{st}')
        if st == 'SAT': break
    print(f' n={n} |G|={ng} periodic:', ' '.join(per), flush=True)
    for R in Rs:
        RR = R * math.sqrt(n)
        t = time.time()
        pts, E = patch(Ok, G, RR)
        kv, Ep = prune_degree(len(pts), E, 3)
        st3, _ = solve(len(kv), Ep, 3, timeout=120) if len(Ep) else ('SAT', None)
        st2, _ = solve(len(pts), E, 2, timeout=60) if len(E) else ('SAT', None)
        print(f'   R={R}*sqrt(n): pts={len(pts)} edges={len(E)} 3core={len(kv)} 3col={st3} 2col={st2} t={time.time()-t:.1f}', flush=True)
