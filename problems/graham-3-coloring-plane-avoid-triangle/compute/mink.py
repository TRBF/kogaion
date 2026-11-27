"""Minkowski-sum point sets in a multiquadratic field, Heule/de Grey style.
U = { omega^i * rho1^j1 * rho2^j2 ... } unit vectors; P_k = sums of <= k elements of U.
Integer representation: everything scaled by a common denominator DEN."""
import numpy as np, math, itertools, time, sys, json
from fractions import Fraction as F
from mq import MQ
from core import find_copies, prune_degree, solve

def field_setup(name):
    if name == 'moser':   # Q(sqrt-3, sqrt-11): omega and rho (cos = 5/6)
        K = MQ([-3, -11]); s3 = K.sqrt_of(-3); s11 = K.sqrt_of(-11)
        om = K.lin((F(-1, 2), K.one()), (F(1, 2), s3))
        rho = K.lin((F(5, 6), K.one()), (F(1, 6), s11))
        return K, om, [rho]
    if name == 'm15':     # Q(sqrt-3, sqrt-15): rho cos=7/8
        K = MQ([-3, -15]); s3 = K.sqrt_of(-3); s = K.sqrt_of(-15)
        om = K.lin((F(-1, 2), K.one()), (F(1, 2), s3))
        rho = K.lin((F(7, 8), K.one()), (F(1, 8), s))
        return K, om, [rho]
    if name == 'm2':      # Q(sqrt-3, sqrt-2): rho cos=1/3
        K = MQ([-3, -2]); s3 = K.sqrt_of(-3); s = K.sqrt_of(-2)
        om = K.lin((F(-1, 2), K.one()), (F(1, 2), s3))
        rho = K.lin((F(1, 3), K.one()), (F(2, 3), s))
        return K, om, [rho]
    if name == 'g239':    # Q(sqrt-3, sqrt-239): rho = alpha/conj(alpha), alpha=(1+sqrt-239)/2 (norm 60)
        K = MQ([-3, -239]); s3 = K.sqrt_of(-3); s = K.sqrt_of(-239)
        om = K.lin((F(-1, 2), K.one()), (F(1, 2), s3))
        al = K.lin((F(1, 2), K.one()), (F(1, 2), s))
        rho = K.div(al, K.conj(al))
        return K, om, [rho]
    raise ValueError

def powr(K, x, j):
    r = K.one()
    if j < 0:
        x = K.inv(x); j = -j
    for _ in range(j):
        r = K.mul(r, x)
    return r

def unit_set(K, om, rhos, J):
    U = {}
    for i in range(6):
        for js in itertools.product(range(-J, J + 1), repeat=len(rhos)):
            u = powr(K, om, i)
            for r, j in zip(rhos, js):
                u = K.mul(u, powr(K, r, j))
            U[u] = (i,) + js
    return U

def to_int(vecs):
    den = 1
    for v in vecs:
        for c in v:
            den = den * c.denominator // math.gcd(den, c.denominator)
    return den, np.array([[int(c * den) for c in v] for v in vecs], dtype=np.int64)

def sumset(Uint, k, maxpts=200000):
    S = np.zeros((1, Uint.shape[1]), dtype=np.int64)
    for t in range(k):
        S = np.unique(np.vstack([S] + [S + u for u in Uint]), axis=0)
        if len(S) > maxpts:
            break
    return S

if __name__ == '__main__':
    field = sys.argv[1]; J = int(sys.argv[2]); kmax = int(sys.argv[3])
    zspec = sys.argv[4]  # e.g. 'r1' = rho, 'r2' = rho^2, 'r1o5' = rho*omega^5 ...
    K, om, rhos = field_setup(field)
    # parse z = omega^a rho^b [+1]
    import re
    if zspec.startswith('q'):
        xs, ys = zspec[1:].split(',')
        z = K.lin((F(xs), K.one()), (F(ys), K.sqrt_of(-3)))
    else:
        m = re.fullmatch(r'(1\+)?o(\d)r(-?\d)', zspec)
        z = K.mul(powr(K, om, int(m.group(2))), powr(K, rhos[0], int(m.group(3))))
        if m.group(1): z = K.add(K.one(), z)
    zc = K.c(z)
    s = sorted([1, abs(zc), abs(1 - zc)])
    print('field', field, 'J', J, 'z', zspec, zc, 'shape', [round(x / s[2], 4) for x in s], flush=True)
    U = unit_set(K, om, rhos, J)
    import os
    gens_ = list(U)
    if os.environ.get('WITHZ'):
        gens_ += [K.mul(u, z) for u in U] + [K.mul(u, K.conj(z)) for u in U]
    den, Uint = to_int(gens_)
    basis = np.array(K.basis_c) / den
    for k in range(2, kmax + 1):
        t = time.time()
        S = sumset(Uint, k)
        pts = S @ basis
        E = find_copies(pts, zc)
        kv, Ep = prune_degree(len(pts), E, 3)
        st3, _ = solve(len(kv), Ep, 3, timeout=300) if len(Ep) else ('SAT', None)
        st2, _ = solve(len(pts), E, 2, timeout=60) if len(E) else ('SAT', None)
        print(f' k={k} pts={len(pts)} edges={len(E)} e/v={len(E)/len(pts):.2f} 3core={len(kv)}/{len(Ep)} 3col={st3} 2col={st2} t={time.time()-t:.1f}', flush=True)
