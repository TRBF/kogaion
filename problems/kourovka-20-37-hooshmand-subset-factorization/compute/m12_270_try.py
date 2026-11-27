#!/usr/bin/env python
"""Targeted search for M12, a=270, b=352 with A = H X (|H|=54 or 27), B = Y K (K = 1 or C11), DLX exact cover.
usage: m12_270_try.py Horder Korder ntries nodelimit restarts seed"""
import json, sys, time, numpy as np
from factor import Group, exact_cover_dlx
ho, ko, ntries, nodes, restarts, seed = map(int, sys.argv[1:7])
D = json.loads(open('groups/M12_full.json').read().replace("\\\n", ""))
G = Group(D['gens'], 12); a, b = 270, 352
Hs = [s for s in D['subgroups'] if s['order'] == ho]
Ks = [s for s in D['subgroups'] if s['order'] == ko] if ko > 1 else [dict(order=1, gens=[], desc='1')]
rng = np.random.default_rng(seed)
t0 = time.time()
for H in Hs:
  for K in Ks:
    N, lab = G.double_coset_labels(H['gens'], K['gens']); assert N * ho * ko == G.n
    nx, ny = a // ho, b // ko
    for t in range(ntries):
        X = [G.identity] + list(rng.choice(G.n, nx - 1, replace=False))
        if len(set(lab[X])) < nx: continue
        M = np.stack([lab[G.lookup(G.E[:, G.E[x][G.base]])] for x in X]); Ms = np.sort(M, axis=0)
        cy = np.nonzero(np.all(Ms[1:] != Ms[:-1], axis=0))[0]
        uniq, first = np.unique(Ms[:, cy].T, axis=0, return_index=True)
        sol = exact_cover_dlx([tuple(r) for r in uniq], N, nodelimit=nodes, restarts=restarts, seed=seed * 1000 + t)
        print(f"H={H['desc']} K={K.get('desc')} N={N} try {t}: ncand={len(uniq)} result={'SAT' if isinstance(sol, list) else sol} t={time.time()-t0:.0f}s", flush=True)
        if isinstance(sol, list):
            Y = [int(cy[first[j]]) for j in sol]
            Hel = G.subgroup(H['gens']); Kel = G.subgroup(K['gens'])
            A = np.unique(np.concatenate([G.lookup(G.E[x][G.E[Hel][:, G.base]]) for x in X]))
            B = np.unique(np.concatenate([G.lookup(G.E[Kel][:, G.E[y][G.base]]) for y in Y]))
            cnt = G.products_check(A, B); print("CHECK", len(A), len(B), cnt, flush=True)
            if cnt == G.n and len(A) == a and len(B) == b:
                json.dump(dict(name='M12', order=G.n, degree=12, gens=D['gens'], results={'270': dict(a=a, b=b, found=True,
                    info=dict(H=ho, K=ko, Hdesc=H['desc'], Kdesc=K.get('desc'), X=[G.E[x].tolist() for x in X]),
                    A=[G.E[i].tolist() for i in A], B=[G.E[i].tolist() for i in B])}), open(f'found_M12_270_{ho}_{ko}_{seed}.json', 'w'))
                sys.exit(0)
