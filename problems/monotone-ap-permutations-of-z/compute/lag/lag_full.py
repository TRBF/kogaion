"""Same instance as lag_window.py but with full transitivity up front (no CEGAR),
solved by a chosen pysat solver.  usage: lag_full.py n num den mode solver [cnf_out] [proof_out]"""
import sys, time, json, resource, itertools
from fractions import Fraction
sys.path.insert(0, __file__.rsplit('/', 2)[0] + '/tools')
from ordsat import OrderSAT, verify
from pysat.solvers import Solver
n = int(sys.argv[1]); lam = Fraction(int(sys.argv[2]), int(sys.argv[3])); mode = sys.argv[4]; sname = sys.argv[5]
cnf_out = sys.argv[6] if len(sys.argv) > 6 else None
proof_out = sys.argv[7] if len(sys.argv) > 7 else None
S = list(range(0 if mode == 'nat' else -n, n + 1))
t0 = time.time()
E = OrderSAT(S)
forced = set()
for x in S:
    for y in S:
        if x != y and not (mode == 'same' and x * y < 0) and abs(y) > lam * abs(x):
            E.before(x, y); forced.add((x, y))
if mode != 'nat':
    E.before(1, -1)
# transitivity: skip triples where all three pairs are forced (redundant)
idx = E.idx
def isf(a, b): return (a, b) in forced or (b, a) in forced
cnt = 0
for a, b, c in itertools.combinations(S, 3):
    if isf(a, b) and isf(b, c) and isf(a, c):
        continue
    E._trans(idx[a], idx[b], idx[c]); cnt += 1
print(f"built: vars={E.nvars} clauses={len(E.clauses)} trans_triples={cnt} {time.time()-t0:.1f}s", flush=True)
if cnf_out:
    E.write_cnf(cnf_out)
s = Solver(name=sname, bootstrap_with=E.clauses, with_proof=bool(proof_out))
ok = s.solve()
mem = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024
if ok:
    model = set(l for l in s.get_model() if l > 0)
    succ = {x: sum(1 for y in S if y != x and E.B(x, y) in model or (y != x and -E.B(x, y) < 0 and False)) for x in S}
    # rebuild order from model: count how many y come after x
    after = {x: sum(1 for y in S if y != x and ((E.B(x, y) > 0 and E.B(x, y) in model) or (E.B(x, y) < 0 and -E.B(x, y) not in model))) for x in S}
    seq = sorted(S, key=lambda x: -after[x])
    assert verify(seq)
    print(f"n={n} lam={lam} mode={mode} solver={sname}: SAT {time.time()-t0:.1f}s mem={mem}MB", flush=True)
    print("ORDER", json.dumps(seq))
else:
    print(f"n={n} lam={lam} mode={mode} solver={sname}: UNSAT {time.time()-t0:.1f}s mem={mem}MB", flush=True)
    if proof_out:
        with open(proof_out, 'w') as f:
            for line in s.get_proof():
                f.write(line + '\n')
