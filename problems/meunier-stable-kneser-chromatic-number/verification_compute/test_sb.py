"""Empirical soundness test of encode.py symmetry breaking (clique fixing + value precedence):
random proper c-colourings (found by randomized solver on my SB-free CNF) are canonicalised by
(i) mapping clique colours to 0..q-1 and (ii) renaming remaining colours by first occurrence over the
non-clique vertices in index order; the canonical colouring (as primary units) must be consistent with encode.py's CNF."""
import sys, random
sys.path.insert(0, "/data/code/conjecturesgobrr/problems/meunier-stable-kneser-chromatic-number/compute")
from encode import encode
from vkg import cnf as mycnf
from pysat.solvers import Cadical195, Minisat22
def test(s, k, n, c, trials=30, nostar=False):
    nv, cls, info, V = encode(s, k, n, c, sb=True, nostar=nostar, check=True)
    idx = {frozenset(K): i for i, K in enumerate(V)}
    Q = [idx[frozenset(K)] for K in info["clique"]]; q = len(Q)
    mnv, mcl, mV = mycnf(n, k, s, c, fix=False, nostar=nostar)
    assert [frozenset(K) for K in mV] == [frozenset(K) for K in V]
    N = len(V); ok = 0
    for t in range(trials):
        random.seed(t)
        amo = [[-(v*c+a+1), -(v*c+b+1)] for v in range(N) for a in range(c) for b in range(a+1, c)]
        S = Minisat22(bootstrap_with=mcl + amo)
        # random phase via random assumptions on a few vars then fallback
        assum = []
        for v in random.sample(range(N), min(N, 6)):
            assum.append(v*c + random.randrange(c) + 1)
        if not S.solve(assumptions=assum):
            if not S.solve(): print("my CNF UNSAT", s,k,n,c); return
        M = set(l for l in S.get_model() if l > 0); S.delete()
        col = [min(j for j in range(c) if v*c+j+1 in M) for v in range(N)]
        perm = {}
        for j, v in enumerate(Q): perm[col[v]] = j
        assert len(perm) == q
        nxt = q
        for v in range(N):
            if v in set(Q): continue
            if col[v] not in perm: perm[col[v]] = nxt; nxt += 1
        new = [perm[col[v]] for v in range(N)]
        units = [v*c + new[v] + 1 for v in range(N)] + [-(v*c+j+1) for v in range(N) for j in range(c) if j != new[v]]
        T = Cadical195(bootstrap_with=cls); r = T.solve(assumptions=units); T.delete()
        ok += r
    print(f"(s,k,n,c)=({s},{k},{n},{c}) nostar={nostar}: {ok}/{trials} canonicalised colourings satisfy encode.py CNF")
test(3, 4, 15, 6); test(3, 4, 15, 7); test(5, 3, 17, 7); test(5, 3, 17, 8); test(3, 3, 12, 7); test(5, 4, 22, 8)
test(5, 3, 17, 8, nostar=True); test(3, 4, 16, 8, nostar=True)
test(3, 4, 15, 6, nostar=True)
