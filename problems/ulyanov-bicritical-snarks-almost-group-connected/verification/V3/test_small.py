import sys, itertools, random
import numpy as np
from core import *

def partitions_by_T(n, edges):
    m = len(edges)
    P = {}
    for mask in range(1 << m):
        p = list(range(n)); deg = [0] * n
        def f(x):
            while p[x] != x:
                p[x] = p[p[x]]; x = p[x]
            return x
        for i in range(m):
            if mask >> i & 1:
                u, v = edges[i]; deg[u] ^= 1; deg[v] ^= 1
                p[f(u)] = f(v)
        T = sum(1 << v for v in range(n) if deg[v])
        blocks = {}
        for x in range(n):
            blocks[f(x)] = blocks.get(f(x), 0) | (1 << x)
        P.setdefault(T, set()).add(tuple(sorted(blocks.values())))
    return P

def maximal(parts):
    parts = list(parts)
    def finer(p, q):  # p finer-or-equal than q
        return all(any((K & ~L) == 0 for L in q) for K in p)
    out = []
    for p in parts:
        if not any(q != p and finer(p, q) for q in parts):
            out.append(p)
    return out

pc = lambda x: bin(x).count('1')

def star_ok(n, T, beta, parts, eps):
    for p in parts:
        ok = True
        for K in p:
            lhs = pc(K & beta) % 2
            rhs = (pc(K) - eps * (pc(K & T) // 2)) % 2
            if lhs != rhs: ok = False; break
        if ok: return True
    return False

def gf2_solve(rows, n):
    """rows: list of (mask, rhs). returns a solution mask or None"""
    piv = []
    for m, r in rows:
        for pm, pr, pb in piv:
            if m >> pb & 1: m ^= pm; r ^= pr
        if m == 0:
            if r: return None
            continue
        b = m.bit_length() - 1
        piv = [(pm ^ m, pr ^ r, pb) if pm >> b & 1 else (pm, pr, pb) for pm, pr, pb in piv]
        piv.append((m, r, b))
    sol = 0
    for pm, pr, pb in piv:
        if pr: sol |= 1 << pb
    return sol

def b_of(n, T, beta):
    return encode([((T >> v) & 1) + 2 * ((beta >> v) & 1) for v in range(n)])

def main(files):
    for fn in files:
        for line in open(fn):
            n, edges = g6_decode(line)
            if colourable(n, edges): continue
            g = line.strip()
            m = len(edges)
            res = {}
            for grp in ('Z22', 'Z4'):
                st, ct = dp_admissible(n, edges, grp, counts=(n <= 10))
                res[grp] = (st, ct)
            adm = {g_: set(res[g_][0].tolist()) for g_ in res}
            cnt = {g_: dict(zip(res[g_][0].tolist(), res[g_][1].tolist())) for g_ in res}
            zs = {g_: zero_sum_all(n, g_) for g_ in res}
            NA = {g_: set(zs[g_].tolist()) - adm[g_] for g_ in res}
            # admissible sets subset of zero-sum
            for g_ in res: assert adm[g_] <= set(zs[g_].tolist())
            P = partitions_by_T(n, edges)
            Vmask = (1 << n) - 1
            bad = [T for T in range(1 << n) if pc(T) % 2 == 0 and not any(len(p) == 1 for p in P.get(T, []))]
            # (*) prediction
            pred = {'Z22': set(), 'Z4': set()}
            shift_ok = True; shiftinfo = []
            for T in bad:
                mx = maximal(P.get(T, []))
                for eps, g_ in ((0, 'Z22'), (1, 'Z4')):
                    for beta in range(1 << n):
                        b = b_of(n, T, beta)
                        # zero-sum test
                        if g_ == 'Z22':
                            zsum = pc(T) % 2 == 0 and pc(beta) % 2 == 0
                        else:
                            zsum = (pc(T) + 2 * pc(beta)) % 4 == 0
                        if not zsum: continue
                        if not star_ok(n, T, beta, P.get(T, []), eps):
                            pred[g_].add(b)
                        # maximal-only gives same
                        assert star_ok(n, T, beta, P.get(T, []), eps) == star_ok(n, T, beta, mx, eps)
                # shift set
                rows = []
                for p in mx:
                    for K in p:
                        rows.append((K, (pc(K & T) // 2) % 2))
                R = gf2_solve(rows, n)
                if T != 0 and R is None: shift_ok = False
                if R is not None:
                    # check bijection per T
                    for beta in range(1 << n):
                        b4 = b_of(n, T, beta); b2 = b_of(n, T, beta ^ R)
                        z4 = (pc(T) + 2 * pc(beta)) % 4 == 0
                        z2 = pc(beta ^ R) % 2 == 0
                        assert z4 == z2, ('shift zs', g, T, R)
                        if z4:
                            assert (b4 in NA['Z4']) == (b2 in NA['Z22']), ('shift', g, T)
            for g_ in res:
                assert pred[g_] == NA[g_], ('star mismatch', g, g_, len(pred[g_]), len(NA[g_]))
            # Thm 4.3
            for b in zs['Z4'].tolist():
                vals = decode(b, n)
                T = [v for v in range(n) if vals[v] & 1]
                if len(T) > 2: continue
                b2v = list(vals)
                if T:
                    b2v[T[0]] ^= 2
                b2 = encode(b2v)
                assert (b in adm['Z4']) == (b2 in adm['Z22']), ('4.3', g)
                if n <= 10:
                    assert cnt['Z4'].get(b, 0) == cnt['Z22'].get(b2, 0), ('4.3 cnt', g)
            if shift_ok:
                assert len(NA['Z4']) == len(NA['Z22']), ('4.6', g)
            # Thm 2.1
            bic = True
            for u, v in itertools.combinations(range(n), 2):
                col = colourable(n, edges, (u, v))
                bic &= col
                bs = []
                for c in (1, 2, 3):
                    vals = [0] * n; vals[u] = c; vals[v] = c
                    bs.append(encode(vals) in adm['Z22'])
                    vals = [0] * n; vals[u] = c; vals[v] = (-c) & 3
                    bs.append(encode(vals) in adm['Z4'])
                assert all(x == col for x in bs), ('2.1', g, u, v)
            # Thm 3.1
            for tri in itertools.combinations(range(n), 3):
                ad = []
                for perm in itertools.permutations((1, 2, 3)):
                    vals = [0] * n
                    for x, a in zip(tri, perm): vals[x] = a
                    ad.append(encode(vals) in adm['Z22'])
                for two in range(3):
                    for o in (1, 3):
                        vals = [0] * n
                        for i, x in enumerate(tri): vals[x] = 2 if i == two else o
                        ad.append(encode(vals) in adm['Z4'])
                assert len(set(ad)) == 1, ('3.1', g, tri)
            almost = {g_: NA[g_] == {0} for g_ in NA}
            if almost['Z22'] or almost['Z4']:
                assert bic, ('2.2', g)
            if bad == [0]:
                assert almost['Z22'] and almost['Z4'], ('1.5', g)
            print(g, n, 'bic', bic, 'bad', len(bad), 'NA22', len(NA['Z22']), 'NA4', len(NA['Z4']), 'shiftall', shift_ok, flush=True)

if __name__ == '__main__':
    set_zs = None
    main(sys.argv[1:])
