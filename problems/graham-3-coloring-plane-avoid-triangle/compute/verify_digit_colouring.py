"""Independent check of the 'residue (digit) colouring' explanation:
in K = Q(sqrt-3, sqrt-11), points of the Minkowski sets are 2-integral; reduce
mod a prime P | 2 (residue field F_4) and 2-colour by F_4 = {0,1} u {z,z^2}.
Claim: no monochromatic copy of T=(0,1,rho) (rho=(5+sqrt-11)/6) among these points."""
import numpy as np, sys
from fractions import Fraction as F
from mink import *
K, om, rhos = field_setup('moser')
J, k = int(sys.argv[1]), int(sys.argv[2])
U = unit_set(K, om, rhos, J)
# coordinates in basis (1, sqrt-3, sqrt-11, sqrt33) -> basis (1, w, a, wa), w=(-1+s3)/2, a=(1+s11)/2
# s3 = 2w+1 ; s11 = 2a-1 ; s33 = -s3*s11 = -(2w+1)(2a-1) = -(4wa -2w +2a -1)
def conv(x):
    c0, c3, c11, c33 = x  # index bitmask: 0->1, 1->sqrt-3, 2->sqrt-11, 3->product sqrt-3*sqrt-11
    # note: basis element 3 in MQ is sqrt(-3)*sqrt(-11) (as complex numbers), = -sqrt33
    # x = c0 + c3 (2w+1) + c11 (2a-1) + c33 (2w+1)(2a-1)
    one = c0 + c3 - c11 - c33
    w = 2 * c3 - 2 * c33
    a = 2 * c11 + 2 * c33
    wa = 4 * c33
    return (one, w, a, wa)
def red2(q):  # Fraction with odd denominator -> F_2
    assert q.denominator % 2 == 1, q
    return (q.numerator * pow(q.denominator, -1, 2)) % 2
def f4(x, choice):
    # F_4 elements as (u,v) = u + v z, z^2 = z + 1 ; w -> z, a -> z (choice 0) or z^2 (choice 1)
    one, w, a, wa = [red2(c) for c in conv(x)]
    zz = (0, 1); z2 = (1, 1)
    def add(p, q): return ((p[0] + q[0]) % 2, (p[1] + q[1]) % 2)
    def mul(p, q):
        # (p0 + p1 z)(q0 + q1 z) = p0q0 + (p0q1+p1q0) z + p1q1 (z+1)
        return ((p[0]*q[0] + p[1]*q[1]) % 2, (p[0]*q[1] + p[1]*q[0] + p[1]*q[1]) % 2)
    ai = zz if choice == 0 else z2
    r = (0, 0)
    for c, e in ((one, (1, 0)), (w, zz), (a, ai), (wa, mul(zz, ai))):
        if c: r = add(r, e)
    return r
pts_exact = [K.zero()]
Ulist = list(U)
S = {K.zero()}
for t in range(k):
    S = S | {K.add(s, u) for s in S for u in Ulist}
pts_exact = list(S)
pts = np.array([K.c(p) for p in pts_exact])
rho = rhos[0]
E = find_copies(pts, K.c(rho))
print('points', len(pts), 'copies', len(E))
for choice in (0, 1):
    r = [f4(p, choice) for p in pts_exact]
    col2 = np.array([0 if x in ((0, 0), (1, 0)) else 1 for x in r])
    e = np.asarray(E)
    mono = ((col2[e[:, 0]] == col2[e[:, 1]]) & (col2[e[:, 1]] == col2[e[:, 2]])).sum()
    # also check digits distinct in each copy
    lab = np.array([x[0] + 2 * x[1] for x in r])
    distinct = ((lab[e[:, 0]] != lab[e[:, 1]]) & (lab[e[:, 1]] != lab[e[:, 2]]) & (lab[e[:, 0]] != lab[e[:, 2]])).sum()
    print('prime choice', choice, 'monochromatic copies under F4 2-colouring:', int(mono), ' copies with 3 distinct residues:', int(distinct), '/', len(e))
