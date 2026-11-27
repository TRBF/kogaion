"""Exact greedy 'closure' growth of point sets in K = Q(sqrt(-d)) for a triangle
T = (0, 1, z), z in K.  At each round, every pair of current points whose
distance equals a side of T proposes the third vertex (all placements, both
orientations); candidate points proposed by >= m pairs (i.e. which would create
>= m new copies of T) are added (top `cap` by multiplicity).

Copies are then enumerated EXACTLY (squared side lengths are rational in K,
and SSS congruence: a triple whose multiset of squared side lengths equals
T's is a congruent copy of T)."""
import numpy as np
from fractions import Fraction as F
from collections import Counter, defaultdict
from scipy.spatial import cKDTree
from qfield import K


class Tri:
    def __init__(self, Kf, z):
        self.K = Kf
        self.z = z
        one = (F(1), F(0)); zero = (F(0), F(0))
        self.V = [zero, one, z]
        s = [Kf.norm(Kf.sub(self.V[i], self.V[j])) for i, j in ((0, 1), (1, 2), (0, 2))]
        self.sides2 = sorted(s)
        # placements: for each ordered pair of vertices (i,j) of T, the third
        # vertex k in coordinates relative to edge vi->vj: w = (vk-vi)/(vj-vi)
        # (and conj for reflected copies)
        self.place = defaultdict(set)  # side^2 -> set of w (as K elems)
        for i in range(3):
            for j in range(3):
                if i == j:
                    continue
                k = 3 - i - j
                e = Kf.sub(self.V[j], self.V[i])
                w = Kf.div(Kf.sub(self.V[k], self.V[i]), e)
                n2 = Kf.norm(e)
                self.place[n2].add(w)
                self.place[n2].add(Kf.conj(w))
        self.place = {k: list(v) for k, v in self.place.items()}

    def float_sides(self):
        return sorted(float(s) ** 0.5 for s in self.sides2)


def pairs_at(Kf, pts, cpts, lengths2):
    """Exact pairs (i<j) with |pi-pj|^2 in lengths2 (floats to prefilter)."""
    xy = np.c_[cpts.real, cpts.imag]
    tree = cKDTree(xy)
    out = defaultdict(list)
    for L2 in lengths2:
        L = float(L2) ** 0.5
        pr = tree.query_pairs(L + 1e-7, output_type='ndarray')
        if len(pr) == 0:
            continue
        dd = np.abs(cpts[pr[:, 0]] - cpts[pr[:, 1]])
        pr = pr[np.abs(dd - L) < 1e-7]
        for i, j in pr.tolist():
            if Kf.norm(Kf.sub(pts[i], pts[j])) == L2:
                out[L2].append((i, j))
    return out


def exact_copies(Kf, T, pts, cpts=None):
    if cpts is None:
        cpts = np.array([Kf.c(p) for p in pts])
    index = {p: i for i, p in enumerate(pts)}
    prs = pairs_at(Kf, pts, cpts, set(T.sides2))
    edges = set()
    for L2, plist in prs.items():
        for (i, j) in plist:
            for (a, b) in ((i, j), (j, i)):
                e = Kf.sub(pts[b], pts[a])
                for w in T.place[L2]:
                    r = Kf.add(pts[a], Kf.mul(e, w))
                    k = index.get(r)
                    if k is not None and k != a and k != b:
                        edges.add(tuple(sorted((a, b, k))))
    return np.array(sorted(edges), dtype=np.int64).reshape(-1, 3)


def candidates(Kf, T, pts, cpts):
    index = set(pts)
    prs = pairs_at(Kf, pts, cpts, set(T.sides2))
    cnt = Counter()
    for L2, plist in prs.items():
        for (i, j) in plist:
            for (a, b) in ((i, j), (j, i)):
                e = Kf.sub(pts[b], pts[a])
                for w in T.place[L2]:
                    r = Kf.add(pts[a], Kf.mul(e, w))
                    if r not in index:
                        cnt[r] += 1
    # each new copy {a,b,r} is proposed by (a,b) and (b,a) possibly twice; fine as score
    return cnt


def grow(Kf, T, seed, rounds=5, m=2, cap=2000, maxpts=20000, verbose=False):
    pts = list(dict.fromkeys(seed))
    for r in range(rounds):
        cpts = np.array([Kf.c(p) for p in pts])
        cnt = candidates(Kf, T, pts, cpts)
        best = [p for p, c in cnt.most_common() if c >= m][:cap]
        if verbose:
            print(f'round {r}: {len(pts)} pts, {len(cnt)} cands, adding {len(best)}', flush=True)
        if not best:
            break
        pts.extend(best)
        if len(pts) > maxpts:
            break
    return pts
