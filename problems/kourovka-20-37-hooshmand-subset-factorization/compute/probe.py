#!/usr/bin/env python
"""Probe the double-coset exact-cover method for one (a,b) with statistics per (H,K) pair.
usage: probe.py group.json a b [--maxN N] [--ntries T] [--budget C] [--out found.json]
Stops at first success and writes it to --out (same format as factor.py results)."""
import json, sys, time, math, argparse
import numpy as np
from factor import Group, exact_cover_sat, exact_cover_dlx

ap = argparse.ArgumentParser()
ap.add_argument('gj'); ap.add_argument('a', type=int); ap.add_argument('b', type=int)
ap.add_argument('--maxN', type=int, default=2000); ap.add_argument('--ntries', type=int, default=50)
ap.add_argument('--budget', type=int, default=100000); ap.add_argument('--seed', type=int, default=7)
ap.add_argument('--maxcand', type=int, default=12000); ap.add_argument("--solver", default="dlx"); ap.add_argument("--nodes", type=int, default=2000000); ap.add_argument("--out", default=None); ap.add_argument('--only', type=str, default=None, help='h,k')
args = ap.parse_args()
D = json.loads(open(args.gj).read().replace("\\\n", ""))
G = Group(D['gens'], D['degree']); n = G.n; a, b = args.a, args.b
assert a * b == n
rng = np.random.default_rng(args.seed)
subs = [dict(order=1, gens=[], desc='1')] + D['subgroups']
def logE(N, nx, ny, ncand):
    """log10 of expected number of exact covers if the candidate sets were uniformly random (heuristic)."""
    from math import lgamma, log
    lc = lambda n, k: lgamma(n + 1) - lgamma(k + 1) - lgamma(n - k + 1)
    return (lc(ncand, ny) + lgamma(N + 1) - ny * lgamma(nx + 1) - ny * lc(N, nx)) / log(10)
pairs = []
for swapped in (False, True):
    aa, bb = (b, a) if swapped else (a, b)
    for H in subs:
        if aa % H['order']: continue
        for K in subs:
            if bb % K['order'] or math.gcd(H['order'], K['order']) != 1: continue
            N = n // (H['order'] * K['order'])
            nx, ny = aa // H['order'], bb // K['order']
            if N <= args.maxN and nx > 1 and ny > 1 and n // K['order'] <= args.maxcand:
                if args.only and args.only != f"{H['order']},{K['order']}": continue
                pairs.append((-logE(N, nx, ny, n // K['order']), N, H, K, swapped))
pairs.sort(key=lambda t: (t[0], t[1]))
print(f"{D['name']} a={a} b={b}: {len(pairs)} (H,K,orientation) options with N<={args.maxN}", flush=True)
t0 = time.time()
for mlogE, N, H, K, swapped in pairs:
    aa, bb = (b, a) if swapped else (a, b)
    h, k = H['order'], K['order']; nx, ny = aa // h, bb // k
    NN, lab = G.double_coset_labels(H['gens'], K['gens']); assert NN == N
    Hel = G.subgroup(H['gens']); Kel = G.subgroup(K['gens'])
    stats = dict(sat=0, unsat=0, unknown=0, nocover=0)
    for t in range(args.ntries):
        X = [G.identity] + list(rng.choice(n, nx - 1, replace=False))
        if len(set(lab[X])) < nx: continue
        M = np.stack([lab[G.lookup(G.E[:, G.E[x][G.base]])] for x in X])
        Ms = np.sort(M, axis=0)
        ok = np.all(Ms[1:] != Ms[:-1], axis=0)
        cy = np.nonzero(ok)[0]
        uniq, first = np.unique(Ms[:, cy].T, axis=0, return_index=True)
        sets_ = [tuple(r) for r in uniq]
        sol = exact_cover_dlx(sets_, N, nodelimit=args.nodes, restarts=3, seed=t) if args.solver == "dlx" else exact_cover_sat(sets_, N, conf_budget=args.budget)
        if sol is None:
            # distinguish trivially uncoverable points
            stats["unsat"] += 1
        elif sol == 'unknown': stats['unknown'] += 1
        else:
            stats['sat'] += 1
            Y = [int(cy[first[j]]) for j in sol]
            HB = G.E[Hel][:, G.base]
            A = np.unique(np.concatenate([G.lookup(G.E[x][HB]) for x in X]))
            EK = G.E[Kel]
            B = np.unique(np.concatenate([G.lookup(EK[:, G.E[y][G.base]]) for y in Y]))
            if swapped:
                A, B = np.array(sorted(G.inverse(int(i)) for i in B)), np.array(sorted(G.inverse(int(i)) for i in A))
            cnt = G.products_check(A, B)
            print(f"  FOUND swapped={swapped} h={h}({H.get('desc','')}) k={k}({K.get('desc','')}) N={N}: |A|={len(A)} |B|={len(B)} distinct={cnt}", flush=True)
            if args.out and cnt == n:
                json.dump(dict(name=D['name'], order=n, degree=D['degree'], gens=D['gens'],
                    results={str(a): dict(a=a, b=b, found=True, info=dict(H=h, K=k, N=N, swapped=swapped, Hdesc=H.get('desc'), Kdesc=K.get('desc')),
                        A=[G.E[i].tolist() for i in A], B=[G.E[i].tolist() for i in B])}), open(args.out, 'w'))
            print(f"  stats {stats}  ncand(last)={len(uniq)}  t={time.time()-t0:.0f}s", flush=True)
            sys.exit(0)
    print(f"  swapped={swapped} logE={-mlogE:.1f} h={h}({H.get('desc','')}) k={k}({K.get('desc','')}) N={N} nx={nx} ny={ny}: {stats} ncand(last)={len(uniq) if 'uniq' in dir() else '-'} t={time.time()-t0:.0f}s", flush=True)
print("NOT FOUND")
