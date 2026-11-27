"""Can Ho's list of N_0 be the nonnegative part of a 4AP-free list of Z?

Fix the relative order of a finite set Ppos of nonnegatives as in Ho's list (any subset of
a computed prefix: the relative order of placed elements never changes).  Let the negatives
[-M,-1] be ordered freely and merged freely with Ppos.  If no total order of Ppos u [-M,-1]
that extends the fixed order on Ppos avoids monotone 4-APs, then NO list of Z restricting to
Ho's list on N_0 is 4AP-free.  (No omega-condition is needed for this direction.)

usage: extend_half.py L V M [solver]
   L = length of Ho prefix generated, V = keep prefix entries <= V, M = negatives window.
"""
import sys, time, json, itertools
import numpy as np
sys.path.insert(0, __file__.rsplit('/', 1)[0])
sys.path.insert(0, __file__.rsplit('/', 2)[0] + '/tools')
from ho import ho_list
from ap4 import find_4aps, find_4aps_brute
from pysat.solvers import Solver

L = int(sys.argv[1]); V = int(sys.argv[2]); M = int(sys.argv[3])
sname = sys.argv[4] if len(sys.argv) > 4 else 'cadical195'
H = ho_list(min_len=L)[:L]
Ppos = [x for x in H if x <= V]          # in Ho order
rankP = {x: i for i, x in enumerate(Ppos)}
S = sorted(set(Ppos) | set(range(-M, 0)))
N = len(S)
idx = {x: i for i, x in enumerate(S)}
vid = {}
c = 0
for i in range(N):
    for j in range(i + 1, N):
        c += 1
        vid[(i, j)] = c
nv = c


def Bi(i, j):
    return vid[(i, j)] if i < j else -vid[(j, i)]


def B(x, y):
    return Bi(idx[x], idx[y])


cls = []
for x, y in itertools.combinations(Ppos, 2):
    cls.append([B(x, y)] if rankP[x] < rankP[y] else [B(y, x)])
Sset = set(S)
nap = 0
for a in S:
    for d in range(1, (S[-1] - a) // 3 + 1):
        t = [a + k * d for k in range(4)]
        if all(x in Sset for x in t) and not all(x >= 0 for x in t):
            fw = [B(t[k], t[k + 1]) for k in range(3)]
            cls.append([-l for l in fw]); cls.append(fw); nap += 1
isP = [S[i] >= 0 for i in range(N)]
for i, j, k in itertools.combinations(range(N), 3):
    if isP[i] and isP[j] and isP[k]:
        continue
    cls.append([-Bi(i, j), -Bi(j, k), -Bi(k, i)])
    cls.append([-Bi(i, k), -Bi(k, j), -Bi(j, i)])
t0 = time.time()
s = Solver(name=sname, bootstrap_with=cls)
ok = s.solve()
tag = f"L={L} V={V} M={M} |Ppos|={len(Ppos)} mixedAPs={nap} clauses={len(cls)} solver={sname}"
if ok:
    model = set(l for l in s.get_model() if l > 0)
    after = {x: sum(1 for y in S if y != x and ((B(x, y) > 0) == (abs(B(x, y)) in model))) for x in S}
    seq = sorted(S, key=lambda x: -after[x])
    assert not find_4aps(seq) and not find_4aps_brute(seq)
    assert [x for x in seq if x >= 0] == Ppos
    print(f"{tag}: SAT {time.time()-t0:.1f}s", flush=True)
    print("ORDER", json.dumps(seq))
else:
    print(f"{tag}: UNSAT {time.time()-t0:.1f}s", flush=True)
