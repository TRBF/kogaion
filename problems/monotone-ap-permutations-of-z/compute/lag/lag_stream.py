"""Lag-ratio window instance, full (pruned) transitivity, streamed into the solver.

Instance LAG(S, lam, mode): find a total order of S with no monotone 4-AP such that
whenever y is listed before x (and the pair is "controlled"), |y| <= lam*|x|.
  mode 'all'  : S=[-n,n], all pairs controlled
  mode 'same' : S=[-n,n], only pairs of the same sign controlled (0 controlled with all)
  mode 'nat'  : S=[0,n]
Symmetry breaking (modes all/same): 1 before -1 (negation x->-x is a symmetry).
Transitivity clauses are added for every triple with at most one forced pair; triples
with >= 2 forced pairs are implied by the unit clauses (forced relation is transitive,
and two forced pairs at one vertex already exclude both 3-cycles).

usage: lag_stream.py n num den mode solver [cnf_out] [proof_out]
"""
import sys, time, json, resource, os
from fractions import Fraction
import numpy as np
sys.path.insert(0, __file__.rsplit('/', 2)[0] + '/tools')
from ap4 import find_4aps, find_4aps_brute
from pysat.solvers import Solver

n = int(sys.argv[1]); lam = Fraction(int(sys.argv[2]), int(sys.argv[3])); mode = sys.argv[4]
sname = sys.argv[5]
cnf_out = sys.argv[6] if len(sys.argv) > 6 and sys.argv[6] != '-' else None
proof_out = sys.argv[7] if len(sys.argv) > 7 else None
S = list(range(0 if mode == 'nat' else -n, n + 1))
N = len(S)
idx = {x: i for i, x in enumerate(S)}
vid = np.zeros((N, N), dtype=np.int64)
iu = np.triu_indices(N, 1)
vid[iu] = np.arange(1, len(iu[0]) + 1)
nvars = len(iu[0])


def Bi(i, j):
    return int(vid[i, j]) if i < j else -int(vid[j, i])


def B(x, y):
    return Bi(idx[x], idx[y])


absS = np.array([abs(x) for x in S], dtype=object)
# forced[i,j]: i must precede j
forced = np.zeros((N, N), dtype=bool)
for i, x in enumerate(S):
    for j, y in enumerate(S):
        if i != j and not (mode == 'same' and x * y < 0) and abs(y) > lam * abs(x):
            forced[i, j] = True
F = forced | forced.T


def clauses():
    for i in range(N):
        for j in range(N):
            if forced[i, j]:
                yield [Bi(i, j)]
    if mode != 'nat' and n >= 1:
        yield [B(1, -1)]
    Sset = set(S)
    for a in S:
        for d in range(1, (S[-1] - a) // 3 + 1):
            t = [a, a + d, a + 2 * d, a + 3 * d]
            if t[3] in Sset:
                fw = [B(t[0], t[1]), B(t[1], t[2]), B(t[2], t[3])]
                yield [-l for l in fw]
                yield fw
    for i in range(N):
        Fi = F[i]
        for j in range(i + 1, N):
            fij = Fi[j]
            ks = np.arange(j + 1, N)
            nf = fij + F[i, j + 1:].astype(int) + F[j, j + 1:].astype(int)
            for k in ks[nf <= 1]:
                k = int(k)
                yield [-Bi(i, j), -Bi(j, k), -Bi(k, i)]
                yield [-Bi(i, k), -Bi(k, j), -Bi(j, i)]


t0 = time.time()
s = Solver(name=sname, with_proof=bool(proof_out))
ncl = 0
body = open(cnf_out + '.body', 'w') if cnf_out else None
for cl in clauses():
    s.add_clause(cl)
    ncl += 1
    if body:
        body.write(' '.join(map(str, cl)) + ' 0\n')
if body:
    body.close()
    with open(cnf_out, 'w') as f:
        f.write(f"c lag window n={n} lam={lam} mode={mode}; var for (S[i],S[j]) i<j = 'S[i] before S[j]', S={S[0]}..{S[-1]}\n")
        f.write(f"p cnf {nvars} {ncl}\n")
    os.system(f"cat '{cnf_out}.body' >> '{cnf_out}' && rm '{cnf_out}.body'")
tb = time.time() - t0
ok = s.solve()
mem = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024
tag = f"n={n} lam={lam} mode={mode} solver={sname} vars={nvars} clauses={ncl}"
if ok:
    model = s.get_model()
    mv = np.zeros(nvars + 1, dtype=bool)
    m = np.array(model[:nvars]); mv[np.abs(m)] = m > 0
    A = np.zeros((N, N), dtype=bool)
    A[iu] = mv[vid[iu]]; A[(iu[1], iu[0])] = ~mv[vid[iu]]
    seq = [S[i] for i in sorted(range(N), key=lambda i: -A[i].sum())]
    # independent checks: 4-APs (two checkers), lag, transitivity consistency
    pos = {v: p for p, v in enumerate(seq)}
    assert all(A[idx[x], idx[y]] == (pos[x] < pos[y]) for x in S for y in S if x != y)
    assert not find_4aps(seq) and not find_4aps_brute(seq)
    for x in S:
        for y in S:
            if pos[y] < pos[x] and not (mode == 'same' and x * y < 0):
                assert abs(y) <= lam * abs(x)
    print(f"{tag}: SAT build={tb:.1f}s total={time.time()-t0:.1f}s mem={mem}MB", flush=True)
    print("ORDER", json.dumps(seq))
else:
    print(f"{tag}: UNSAT build={tb:.1f}s total={time.time()-t0:.1f}s mem={mem}MB", flush=True)
    if proof_out:
        with open(proof_out, 'w') as f:
            for line in s.get_proof():
                f.write(line + '\n')
        print("proof written", proof_out, flush=True)
