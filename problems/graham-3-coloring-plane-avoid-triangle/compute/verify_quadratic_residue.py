"""Independent check of the residue-colouring lemma in imaginary quadratic fields.
(1) K=Q(sqrt-35), T=(1,1,1/3) isosceles, greedy-grown exact point set: colour by
    the residue mod the ramified prime P5 (residue of a+b sqrt-35 is a mod 5),
    classes {0,1},{2,3},{4}.  Expect 0 monochromatic copies.
(2) K=Q(sqrt-23), T=(0,1,(1+sqrt-23)/2) scaled by sqrt(n), lattice patch: residue
    mod ramified P23 (x + y w -> x + y/2 mod 23); find a 3-colouring of F_23 avoiding
    the residue patterns by SAT, pull back, check 0 monochromatic copies."""
import numpy as np, math, itertools
from fractions import Fraction as F
from qfield import K, tri_from_sides2
from grow import Tri, exact_copies, candidates
from qlat import OK, gens, patch
from core import solve
# ---- (1)
d, z = tri_from_sides2(1, F(1, 9)); Kf = K(d); T = Tri(Kf, z)
pts = list(T.V)
for m in [1, 1, 1, 2, 3]:
    cpts = np.array([Kf.c(p) for p in pts])
    cnt = candidates(Kf, T, pts, cpts)
    pts += [p for p, c in cnt.most_common() if c >= m][:2000]
E = exact_copies(Kf, T, pts)
def res5(p):
    a = p[0]
    assert a.denominator % 5
    return (a.numerator * pow(a.denominator, -1, 5)) % 5
cls = {0: 0, 1: 0, 2: 1, 3: 1, 4: 2}
col = np.array([cls[res5(p)] for p in pts])
mono = ((col[E[:, 0]] == col[E[:, 1]]) & (col[E[:, 1]] == col[E[:, 2]])).sum()
print(f'(1) Q(sqrt-35), T=(1,1,1/3): {len(pts)} points, {len(E)} exact copies, monochromatic under P5-residue colouring: {mono}')
# ---- (2)
Ok = OK(23); zz = (F(0), F(1)); n = 2808
G = gens(Ok, zz, n)
pts2, E2 = patch(Ok, G, 2.5 * math.sqrt(n))
p = 23; inv2 = pow(2, -1, p)
r = lambda v: (v[0] + v[1] * inv2) % p
pats = sorted({(r(g), r(h)) for g, h in G})
edges = [(dd, (dd + a) % p, (dd + b) % p) for dd in range(p) for a, b in pats]
edges = [e for e in edges if len(set(e)) == 3]
st, c23 = solve(p, np.array(edges), 3, timeout=60)
print('(2) residue patterns mod P23:', pats, ' F_23 3-colouring:', st)
col2 = np.array([c23[r(v)] for v in pts2])
mono2 = ((col2[E2[:, 0]] == col2[E2[:, 1]]) & (col2[E2[:, 1]] == col2[E2[:, 2]])).sum()
print(f'    lattice patch: {len(pts2)} points, {len(E2)} copies, monochromatic under pulled-back colouring: {mono2}')
st2, c23b = solve(p, np.array(edges), 2, timeout=60)
print('    F_23 2-colouring of residue patterns:', st2)
