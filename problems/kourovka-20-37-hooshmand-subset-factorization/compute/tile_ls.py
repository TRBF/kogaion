#!/usr/bin/env python
"""Local search for X, Y in the double-coset method: maximize #distinct (H,K)-double cosets H x y K, x in X, y in Y.
A solution with all N double cosets hit gives the exact factorization A = H X, B = Y K.
usage: tile_ls.py group.json a Horder Korder swapped seed maxsteps out.json [Hidx Kidx]"""
import json, sys, time, numpy as np
from factor import Group
gj, a0 = sys.argv[1], int(sys.argv[2]); ho, ko, sw, seed, maxsteps, out = int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6]), int(sys.argv[7]), sys.argv[8]
hi = int(sys.argv[9]) if len(sys.argv) > 9 else 0; ki = int(sys.argv[10]) if len(sys.argv) > 10 else 0
D = json.loads(open(gj).read().replace("\\\n", "")); G = Group(D['gens'], D['degree']); n = G.n
a, b = (n // a0, a0) if sw else (a0, n // a0)
H = [s for s in D['subgroups'] if s['order'] == ho][hi] if ho > 1 else dict(order=1, gens=[], desc='1')
K = [s for s in D['subgroups'] if s['order'] == ko][ki] if ko > 1 else dict(order=1, gens=[], desc='1')
N, lab = G.double_coset_labels(H['gens'], K['gens']); assert N * ho * ko == n
nx, ny = a // ho, b // ko
rng = np.random.default_rng(seed)
Lrow = lambda x: lab[G.lookup(G.E[:, G.E[x][G.base]])]          # label(x*y) for all y
Lcol = lambda y: lab[G.lookup(G.E[y][G.E[:, G.base]])]          # label(x*y) for all x : (xy)[p] = y[x[p]]
X = [G.identity] + list(rng.choice(n, nx - 1, replace=False)); Y = list(rng.choice(n, ny, replace=False))
LX = np.stack([Lrow(x) for x in X])                               # nx x n
cnt = np.zeros(N, dtype=np.int64)
def full_count():
    c = np.zeros(N, dtype=np.int64)
    for y in Y: np.add.at(c, LX[:, y], 1)
    return c
cnt = full_count()
t0 = time.time(); best = 0
for step in range(maxsteps):
    covered = int((cnt > 0).sum())
    if covered > best:
        best = covered
    if covered == N: break
    if step % 200 == 0:
        print(f"step {step} covered {covered}/{N} best {best} t={time.time()-t0:.0f}s", flush=True)
    if rng.random() < 0.9 or nx == 1:
        # y-move: remove a y hitting overlapped points (prefer), add best y
        over = [j for j, y in enumerate(Y) if np.any(cnt[LX[:, y]] > 1)]
        j = int(rng.choice(over)) if over and rng.random() < 0.9 else int(rng.integers(ny))
        np.add.at(cnt, LX[:, Y[j]], -1)
        free = (cnt == 0).astype(np.int64)
        # score = #newly covered points - 2*#collisions (collisions within the set count as well)
        S = free[LX].sum(axis=0) * 3 - nx * 2
        Ssorted = np.sort(LX, axis=0); dup = (Ssorted[1:] == Ssorted[:-1]).sum(axis=0) if nx > 1 else 0
        S = S - 3 * dup
        S = S + rng.random(n) * 1.5     # noise
        ynew = int(np.argmax(S)); Y[j] = ynew
        np.add.at(cnt, LX[:, ynew], 1)
    else:
        i = int(rng.integers(1, nx))  # keep identity in X (normalization)
        for y in Y: np.add.at(cnt, LX[i, y], -1)
        free = (cnt == 0).astype(np.int64)
        others = np.delete(LX, i, axis=0)
        C = np.stack([Lcol(y) for y in Y])                        # ny x n : label(x*y_j) for all x
        S = free[C].sum(axis=0) * 3 - ny * 2
        # collisions among the new row itself
        Cs = np.sort(C, axis=0); S = S - 3 * (Cs[1:] == Cs[:-1]).sum(axis=0)
        S = S + rng.random(n) * 1.5
        xnew = int(np.argmax(S)); X[i] = xnew; LX[i] = Lrow(xnew)
        for y in Y: np.add.at(cnt, LX[i, y], 1)
covered = int((cnt > 0).sum())
print(f"final covered {covered}/{N} steps {step} t={time.time()-t0:.0f}s", flush=True)
if covered == N:
    Hel = G.subgroup(H['gens']); Kel = G.subgroup(K['gens'])
    A = np.unique(np.concatenate([G.lookup(G.E[x][G.E[Hel][:, G.base]]) for x in X]))
    B = np.unique(np.concatenate([G.lookup(G.E[Kel][:, G.E[y][G.base]]) for y in Y]))
    if sw:
        A, B = np.array(sorted(G.inverse(int(i)) for i in B)), np.array(sorted(G.inverse(int(i)) for i in A))
    c = G.products_check(A, B); print("CHECK", len(A), len(B), c, flush=True)
    if c == n:
        json.dump(dict(name=D['name'], order=n, degree=D['degree'], gens=D['gens'], results={str(a0): dict(a=a0, b=n // a0, found=True,
            info=dict(method='local search', H=ho, K=ko, swapped=bool(sw), Hdesc=H.get('desc'), Kdesc=K.get('desc')),
            A=[G.E[i].tolist() for i in A], B=[G.E[i].tolist() for i in B])}), open(out, 'w'))
        print("WROTE", out)
