#!/usr/bin/env python3
"""Generate Lean data modules for the hypercube 1-factorization certificates.

For each d, load a base certificate (m, A, tau) and normalise it so that a_i = e_i for
i < m (permute labels so that the first m label vectors form a basis, then change basis
of F_2^m).  For d in {3,4,5,9,10} the "base" is Q_d itself (m = d, a_i = e_i) with an
explicit witness colouring.  A Python re-implementation of the Lean checker is run on the
result before writing.
"""
import ast, os, sys, random, itertools
sys.set_int_max_str_digits(0)

ROOT = '/data/code/conjecturesgobrr/problems/behague-hypercube-connected-1-factorization-r-d'
LEANDIR = '/data/code/conjecturesgobrr/lean/OpenProblems/OpenProblems/HypercubeFactorization'

def load_base(path):
    lines = open(path).read().split('\n')
    h = lines[0].split(); m, d = int(h[1]), int(h[3])
    A = [int(t) for t in lines[1].split()[1:]]
    tau = [[int(t) for t in lines[2 + y].split()] for y in range(2 ** m)]
    assert len(A) == d and all(len(r) == d for r in tau)
    return m, d, A, tau

def load_witness(path, d):
    E = ast.literal_eval(open(path).read())
    tau = [[None] * d for _ in range(2 ** d)]
    for (u, v), c in E:
        w = u ^ v; i = w.bit_length() - 1; assert w == 1 << i
        tau[u][i] = c; tau[v][i] = c
    assert all(t is not None for r in tau for t in r)
    return d, d, [1 << i for i in range(d)], tau

def normalise(m, d, A, tau):
    # greedy pivots
    piv, basis = [], []  # basis: list of (vec) reduced
    def red(v, B):
        for b in B:
            v = min(v, v ^ b)
        return v
    for i in range(d):
        r = red(A[i], basis)
        if r:
            piv.append(i); basis.append(r); basis.sort(reverse=True)
        if len(piv) == m: break
    assert len(piv) == m
    order = piv + [i for i in range(d) if i not in piv]
    A1 = [A[i] for i in order]
    tau1 = [[row[i] for i in order] for row in tau]
    # P: column j = A1[j]; new coords y' with y = P y'. y' -> y map:
    def P(yp):
        y = 0
        for j in range(m):
            if yp >> j & 1: y ^= A1[j]
        return y
    Pinv = {P(yp): yp for yp in range(2 ** m)}
    assert len(Pinv) == 2 ** m
    A2 = [Pinv[a] for a in A1]
    tau2 = [tau1[P(yp)] for yp in range(2 ** m)]
    assert all(A2[j] == 1 << j for j in range(m))
    return m, d, A2, tau2

# ---- Python mirror of the Lean checker ----
def check_global(m, d, A, tau, sig):
    if not (0 < d and m <= d and d <= 64): return False
    if any(A[i] != 1 << i for i in range(m)): return False
    if any(A[i] >= 2 ** m for i in range(d)): return False
    for y in range(2 ** m):
        for i in range(d):
            if not (tau[y][i] < d and tau[y ^ A[i]][i] == tau[y][i] and sig[y][tau[y][i]] == i):
                return False
    return True

def reduce(B, v):
    for b in B: v = min(v, v ^ b)
    return v

def check_triple(m, d, A, tau, sig, S):
    """Mirror of the Lean `checkTriple` (DFS with stack, basis capped at d - m)."""
    pot = {0: 0}; st = [0]; B = []
    fuel = 2 ** m + 1
    while fuel > 0 and st:
        fuel -= 1
        y = st.pop(0)
        if y not in pot: continue
        v = pot[y]
        for s in S:
            i = sig[y][s]; z = y ^ A[i]
            if tau[y][i] == s and i < d and y < 2 ** m:
                if z in pot:
                    g = v ^ (1 << i) ^ pot[z]
                    if g == 0 or len(B) == d - m: continue
                    r = reduce(B, g)
                    if r:
                        B.append(r); B.sort(reverse=True)
                else:
                    pot[z] = v ^ (1 << i); st.insert(0, z)
    if len(pot) != 2 ** m: return False
    return all(reduce(B, (1 << f) ^ A[f]) == 0 for f in range(m, d))

def tree_lit(vals, lo, n):
    # vals indexed by key; trie by bits LSB first; level l splits on bit l
    # build recursively: keys with given low bits
    def build(prefix, lvl):
        if lvl == n:
            return f"(.leaf {hex(vals[prefix])})"
        return f"(.node {build(prefix, lvl + 1)} {build(prefix | (1 << lvl), lvl + 1)})"
    return build(0, 0)

def pack(vals, w):
    x = 0
    for k, v in enumerate(vals):
        assert 0 <= v < 2 ** w
        x |= v << (w * k)
    return x

def emit(d, m, A, tau, src, check_all=True):
    sig = [[None] * d for _ in range(2 ** m)]
    for y in range(2 ** m):
        for i in range(d): sig[y][tau[y][i]] = i
    assert check_global(m, d, A, tau, sig)
    if check_all:
        bad = [S for S in itertools.combinations(range(d), 3) if not check_triple(m, d, A, tau, sig, list(S))]
        assert not bad, bad[:5]
    tauP = 0; sigP = 0
    for y in range(2 ** m):
        for i in range(d):
            tauP |= tau[y][i] << (6 * (64 * y + i))
            sigP |= sig[y][i] << (6 * (64 * y + i))
    lines = []
    lines.append("import OpenProblems.HypercubeFactorization.Checker\n")
    lines.append(f"/-! Certificate data for d = {d}, base m = {m}. Source: `{src}` (normalised by gen_lean.py). -/\n")
    lines.append("namespace HypercubeFactorization\n")
    lines.append(f"/-- Normalised base certificate for `d = {d}` (base graph on `2^{m}` vertices). -/")
    lines.append(f"def data{d} : Data where\n  m := {m}\n  d := {d}\n  aPacked := {pack(A, 16)}")
    lines.append(f"  tauPacked := {hex(tauP)}")
    lines.append(f"  sigPacked := {hex(sigP)}\n")
    lines.append("end HypercubeFactorization\n")
    return "\n".join(lines)

def source_for(d):
    if d == 3:
        return (3, 3, [1, 2, 4], [[0, 1, 2] for _ in range(8)]), 'directional factorization'
    if d == 4:
        p = f'{ROOT}/lean/q4_witness.txt'
        return load_witness(p, d), os.path.relpath(p, ROOT)
    if d in (5, 9, 10):
        # small bases found with compute/recursive/quot2 (this formalization run)
        m = {5: 4, 9: 5, 10: 5}[d]
        p = f'{ROOT}/lean/bases/base_m{m}_d{d}.txt'
        return load_base(p), os.path.relpath(p, ROOT)
    for m in (5, 6, 7, 8):
        p = f'{ROOT}/compute/recursive/base_m{m}_d{d}.txt'
        if os.path.exists(p):
            return load_base(p), os.path.relpath(p, ROOT)
    raise FileNotFoundError(d)

if __name__ == '__main__':
    ds = [int(a) for a in sys.argv[1:]]
    for d in ds:
        (m, d_, A, tau), src = source_for(d)
        assert d_ == d
        m, d, A, tau = normalise(m, d, A, tau)
        txt = emit(d, m, A, tau, src)
        open(f'{LEANDIR}/Data{d}.lean', 'w').write(txt)
        print(d, m, 'ok', len(txt))
