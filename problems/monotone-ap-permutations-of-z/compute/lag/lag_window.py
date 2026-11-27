"""Lag-ratio windows (reproducing Lopez Thm L2 independently).

A list of Z has lag ratio <= lam if y listed before x implies |y| <= lam*|x| (+C; C=0 is
WLOG by restricting to multiples of a large M and rescaling, which preserves 4-AP-freeness).
Such a list exists iff every window [-n,n] has an order with no monotone 4-AP obeying the
lag condition (Konig: the lag condition makes any limiting total order have type omega).
Hence UNSAT at a single n proves: every list of Z with lag ratio <= lam has a monotone 4-AP.

usage: lag_window.py n lam_num lam_den [same|all] [nosym] [cnf_out]
"""
import sys, time, json, resource
from fractions import Fraction
sys.path.insert(0, __file__.rsplit('/', 2)[0] + '/tools')
from ordsat import OrderSAT, verify
from ap4 import find_4aps_brute

n = int(sys.argv[1]); lam = Fraction(int(sys.argv[2]), int(sys.argv[3]))
mode = sys.argv[4] if len(sys.argv) > 4 else 'all'
sym = not (len(sys.argv) > 5 and sys.argv[5] == 'nosym')
cnf_out = sys.argv[6] if len(sys.argv) > 6 else None
lo = 0 if mode == 'nat' else -n
S = list(range(lo, n + 1))
t0 = time.time()
E = OrderSAT(S)
nf = 0
for x in S:
    for y in S:
        if x == y:
            continue
        if mode == 'same' and x * y < 0:
            continue
        if abs(y) > lam * abs(x):      # y cannot precede x
            E.before(x, y); nf += 1
if sym and n >= 1 and mode != 'nat':
    E.before(1, -1)   # negation symmetry x -> -x preserves APs, order, lag
res = E.solve()
if cnf_out:
    E.write_cnf(cnf_out)
st = E.stats
if res is None:
    print(f"n={n} lam={lam} mode={mode} sym={sym}: UNSAT  forced={nf} trans={st['trans']} rounds={st['rounds']} {st['time']:.1f}s mem={resource.getrusage(resource.RUSAGE_SELF).ru_maxrss//1024}MB", flush=True)
else:
    assert verify(res) and not find_4aps_brute(res)
    # check lag
    pos = {v: i for i, v in enumerate(res)}
    for x in S:
        for y in S:
            if pos[y] < pos[x] and not (mode == 'same' and x * y < 0):
                assert abs(y) <= lam * abs(x)
    print(f"n={n} lam={lam} mode={mode} sym={sym}: SAT  trans={st['trans']} rounds={st['rounds']} {st['time']:.1f}s mem={resource.getrusage(resource.RUSAGE_SELF).ru_maxrss//1024}MB", flush=True)
    print("ORDER", json.dumps(res))
