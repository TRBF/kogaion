"""Task 4: can Ho's list of N_0 be merged with a mirror image of itself (a list of the
negatives) so that the merged prefix has no monotone 4-AP?

P = first K entries of Ho's list (values >= 0), Q = mirror(P), mirror in {'m1': x->-1-x,
'neg': x->-x (0 dropped)}.  Same-sign relative orders are fixed; only the merge is free.
Variables m(i,j) = "P[i] before Q[j]", monotone in i and j (a lattice path).
Fairness (needed so the merge of the infinite lists is an omega-list, and to make the finite
problem non-trivial): P[i] must come before Q[j] when j >= c*(i+1)+C, and Q[j] before
P[i] when i >= c*(j+1)+C.  With no fairness the trivial merge "all of P, then all of Q"
is a candidate; we report that case too (c = 0 means no fairness).

UNSAT => no merge of the two infinite lists with that fairness has a 4AP-free prefix of
that shape, hence no 4AP-free list of Z of that form.
usage: merge_sat.py K mirror c C
"""
import sys, time, json
sys.path.insert(0, __file__.rsplit('/', 1)[0])
sys.path.insert(0, __file__.rsplit('/', 2)[0] + '/tools')
from ho import ho_list
from ap4 import find_4aps, find_4aps_brute
from pysat.solvers import Solver

K = int(sys.argv[1]); mirror = sys.argv[2]; c = float(sys.argv[3]); C = int(sys.argv[4])
H = ho_list(min_len=K)[:K]
P = H
Q = [-1 - x for x in H] if mirror == 'm1' else [-x for x in H if x != 0]
A, Bn = len(P), len(Q)
posP = {v: i for i, v in enumerate(P)}
posQ = {v: j for j, v in enumerate(Q)}
var = lambda i, j: i * Bn + j + 1
TRUE = A * Bn + 1
cls = [[TRUE]]
for i in range(A):
    for j in range(Bn):
        if j + 1 < Bn:
            cls.append([-var(i, j), var(i, j + 1)])
        if i + 1 < A:
            cls.append([-var(i + 1, j), var(i, j)])
        if c > 0:
            if j >= c * (i + 1) + C:
                cls.append([var(i, j)])
            if i >= c * (j + 1) + C:
                cls.append([-var(i, j)])


def before(x, y):
    """literal for 'x before y' (TRUE/-TRUE for fixed same-sign pairs)"""
    if x in posP and y in posP:
        return TRUE if posP[x] < posP[y] else -TRUE
    if x in posQ and y in posQ:
        return TRUE if posQ[x] < posQ[y] else -TRUE
    if x in posP:
        return var(posP[x], posQ[y])
    return -var(posP[y], posQ[x])


vals = sorted(set(P) | set(Q))
Vs = set(vals)
nap = 0
for a in vals:
    for d in range(1, (vals[-1] - a) // 3 + 1):
        t = [a + k * d for k in range(4)]
        if t[3] not in Vs or not all(x in Vs for x in t):
            continue
        if all(x >= 0 for x in t) or all(x < 0 for x in t):
            continue
        fw = [before(t[k], t[k + 1]) for k in range(3)]
        cls.append([-l for l in fw]); cls.append(fw); nap += 1
t0 = time.time()
s = Solver(name='cadical195', bootstrap_with=cls)
ok = s.solve()
tag = f"K={K} mirror={mirror} c={c} C={C} |P|={A} |Q|={Bn} maxP={max(P)} mixedAPs={nap}"
if ok:
    model = set(l for l in s.get_model() if l > 0)
    # rebuild merged sequence
    seq = []; j = 0
    for i in range(A):
        while j < Bn and var(i, j) not in model:
            seq.append(Q[j]); j += 1
        seq.append(P[i])
    seq += Q[j:]
    assert not find_4aps(seq)
    print(f"{tag}: SAT {time.time()-t0:.1f}s", flush=True)
    print("MERGED", json.dumps(seq))
else:
    print(f"{tag}: UNSAT {time.time()-t0:.1f}s", flush=True)
