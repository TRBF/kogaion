"""HEURISTIC (floating point, sampled) check of simple periodic 3-colourings of
the plane against a triangle T with sides (1, a, b), normalised longest side 1.

(1) Generalised strip ('zebra') colourings: horizontal half-open strips with
    heights h_0..h_{m-1} and colours c_0..c_{m-1} (period L = sum h), m in {3,..,6}.
    For each rotation angle phi (grid) and both mirror images, the vertex
    heights y_i are computed and we test exactly (interval arithmetic) whether
    some vertical translation t puts all three vertices in strips of one colour.
    Translations along the strips are irrelevant.
(2) Hexagonal 3-colouring: regular hexagons of circumradius s, coloured by the
    standard 3-colouring of the hexagonal tiling; Monte-Carlo over placements.

A shape is reported 'avoided' if parameters are found such that no
monochromatic placement occurs on the sampled grid.  This only reproduces the
known Aichholzer-Perz / Mundinger et al. picture approximately; it is not a proof.
"""
import numpy as np, math, sys, json, time

def tri_vertices(a, b):
    # A=(0,0), B=(1,0), C with |AC| = b, |BC| = a
    x = (1 + b * b - a * a) / 2
    y = math.sqrt(max(b * b - x * x, 0.0))
    return np.array([0, 1, complex(x, y)])

PHI = np.linspace(0, 2 * np.pi, 1441)[:-1]

def heights(V, phis=PHI):
    Y = []
    for Vv in (V, np.conj(V)):
        Y.append(np.imag(np.exp(1j * phis)[:, None] * Vv[None, :]))
    return np.vstack(Y)  # (2*nphi, 3)

def strip_mono_exists(Y, hs, cs):
    """Y: (n,3) vertex heights. strips heights hs, colours cs, periodic.
    Return True if some row admits t with all three in same colour."""
    hs = np.asarray(hs, float); L = hs.sum()
    starts = np.r_[0, np.cumsum(hs)[:-1]]
    ncol = max(cs) + 1
    for row in Y:
        d = row - row[0]
        for c in range(ncol):
            # intervals of t in [0,L) such that colour(t + d_i) == c for all i
            ivs = [(0.0, L)]
            for di in d:
                # colour(t+di)=c  <=> (t+di) mod L in strip j with cs[j]==c
                allowed = []
                for j in range(len(hs)):
                    if cs[j] != c:
                        continue
                    lo = (starts[j] - di) % L; hi = lo + hs[j]
                    if hi <= L:
                        allowed.append((lo, hi))
                    else:
                        allowed.append((lo, L)); allowed.append((0.0, hi - L))
                new = []
                for (a0, a1) in ivs:
                    for (b0, b1) in allowed:
                        lo = max(a0, b0); hi = min(a1, b1)
                        if hi - lo > 1e-9:
                            new.append((lo, hi))
                ivs = new
                if not ivs:
                    break
            if ivs:
                return True
    return False

def zebra_search(a, b, tries=300, rng=None):
    rng = rng or np.random.default_rng(0)
    V = tri_vertices(a, b)
    Y = heights(V)
    # candidate families: 3 equal strips with height h; then random strip patterns
    alt = min(abs(V[2].imag), 2 * abs(V[2].imag) / b if b else 1, 2 * abs(V[2].imag) / a if a else 1)
    for h in np.linspace(0.2 * alt, 1.0 * alt, 41):
        if not strip_mono_exists(Y, [h, h, h], [0, 1, 2]):
            return ('zebra3', [float(h)] * 3, [0, 1, 2])
    for _ in range(tries):
        m = int(rng.integers(3, 7))
        cs = list(rng.integers(0, 3, m))
        if len(set(cs)) < 3 or any(cs[i] == cs[(i + 1) % m] for i in range(m)):
            continue
        hs = list(rng.uniform(0.05, 1.0, m) * alt * 1.5)
        if not strip_mono_exists(Y, hs, cs):
            return ('strips', [float(x) for x in hs], [int(c) for c in cs])
    return None

# hexagonal 3-colouring: hex centres on lattice s*sqrt3*(Z + Z w), colour (i - j) mod 3
def hex_colour(P, s):
    # axial coordinates of pointy-top hexes with circumradius s
    x = P.real; y = P.imag
    q = (np.sqrt(3) / 3 * x - y / 3) / s
    r = (2 / 3 * y) / s
    # cube round
    X = q; Z = r; Yc = -X - Z
    rx = np.round(X); ry = np.round(Yc); rz = np.round(Z)
    dx = np.abs(rx - X); dy = np.abs(ry - Yc); dz = np.abs(rz - Z)
    m1 = (dx > dy) & (dx > dz); rx[m1] = -ry[m1] - rz[m1]
    m2 = ~m1 & (dy > dz); ry[m2] = -rx[m2] - rz[m2]
    m3 = ~m1 & ~m2; rz[m3] = -rx[m3] - ry[m3]
    return ((rx - rz).astype(np.int64)) % 3

def hex_search(a, b, nsamp=200000, rng=None):
    rng = rng or np.random.default_rng(1)
    V = tri_vertices(a, b)
    for s in np.linspace(0.15, 1.2, 43):
        ok = True
        for mirror in (False, True):
            Vv = np.conj(V) if mirror else V
            phi = rng.uniform(0, 2 * np.pi, nsamp)
            t = rng.uniform(0, 30 * s, nsamp) + 1j * rng.uniform(0, 30 * s, nsamp)
            P = t[:, None] + np.exp(1j * phi)[:, None] * Vv[None, :]
            col = hex_colour(P.ravel(), s).reshape(-1, 3)
            if np.any((col[:, 0] == col[:, 1]) & (col[:, 1] == col[:, 2])):
                ok = False; break
        if ok:
            return ('hex', float(s))
    return None

if __name__ == '__main__':
    step = float(sys.argv[1]) if len(sys.argv) > 1 else 0.05
    out = []
    t0 = time.time()
    for a in np.arange(step, 1.0 + 1e-9, step):
        for b in np.arange(a, 1.0 + 1e-9, step):
            if a + b < 1 + 1e-9:
                continue
            z = zebra_search(a, b)
            h = None if z else hex_search(a, b, nsamp=50000)
            out.append(dict(a=round(float(a), 4), b=round(float(b), 4), zebra=z, hex=h))
            print(round(a, 3), round(b, 3), 'zebra' if z else '-', 'hex' if h else '-', flush=True)
    json.dump(out, open('periodic_scan.json', 'w'), indent=0)
    print('time', time.time() - t0)
