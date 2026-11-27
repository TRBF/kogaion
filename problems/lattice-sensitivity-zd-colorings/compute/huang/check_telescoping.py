# Sanity check of the key lemma: if the corner function G(z)=F(sum z_i b_i e_i) has
# nonzero Fourier coefficient on S, then some unit subcube x+{0,1}^S (other coords at
# corner values) has F-restriction of full degree |S|.  Also check s(C)>=sqrt(deg G)
# on random colourings of boxes (sensitivity measured inside the box only, which is
# a lower bound for s(C) of any extension).
import itertools, random, math
import numpy as np

def fourier_deg(vals, m):
    # vals: dict from tuple in {0,1}^m to +-1
    deg = -1; best=None
    for S in itertools.product([0,1], repeat=m):
        c = sum(v*(-1)**sum(a*b for a,b in zip(z,S)) for z,v in vals.items())
        if c != 0 and sum(S) > deg:
            deg = sum(S); best = S
    return deg, best

def run(trials=300, d=4, maxb=3, seed=1):
    rng = random.Random(seed)
    for tr in range(trials):
        b = [rng.randint(1, maxb) for _ in range(d)]
        box = list(itertools.product(*[range(bi+1) for bi in b]))
        p = rng.random()
        F = {x: (1 if rng.random() < p else -1) for x in box}
        F[tuple([0]*d)] = 1
        for i in range(d):
            x = [0]*d; x[i] = b[i]; F[tuple(x)] = -1
        G = {z: F[tuple(zi*bi for zi, bi in zip(z, b))] for z in itertools.product([0,1], repeat=d)}
        degG, S = fourier_deg(G, d)
        assert degG >= math.sqrt(2*d/3) - 1e-9, (degG,)
        Sidx = [i for i in range(d) if S[i]]
        found = False
        # base points: coords in S range over [0,b_i-1], others in {0,b_i}
        ranges = [range(b[i]) if S[i] else (0, b[i]) for i in range(d)]
        for x in itertools.product(*ranges):
            md = 0
            for U in itertools.product([0,1], repeat=len(Sidx)):
                y = list(x)
                for j, u in zip(Sidx, U): y[j] += u
                md += (-1)**(len(Sidx)-sum(U)) * F[tuple(y)]
            if md != 0:
                found = True; break
        assert found, "telescoping lemma failed"
        # sensitivity inside the box
        s = 0
        for x in box:
            c = 0
            for i in range(d):
                for e in (-1, 1):
                    y = list(x); y[i] += e; y = tuple(y)
                    if y in F and F[y] != F[x]: c += 1
            s = max(s, c)
        assert s >= math.sqrt(degG) - 1e-9
    print("ok", trials, d, maxb)

run(300, 3, 4, 1); run(200, 4, 3, 2); run(60, 5, 2, 3)
