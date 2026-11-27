"""Side quest / calibration: CEGAR search for NON-2-COLOURABLE finite sets for
flat triangles T=(0,1,z), z = x + y sqrt(-3) in Q(sqrt-3), chosen so that the
residue obstructions (F_4 at 2, F_3 at sqrt-3) do not apply:
  - some squared side has nonzero 3-adic valuation  (kills the sqrt-3 digit colouring)
  - some squared side has nonzero 2-adic valuation  (kills the F_4 digit colouring)
Seeds: T and the 6th roots of unity.  Float search; any UNSAT set is snapped to
the lattice (1/D) Z[omega] and re-verified with exact arithmetic (exact_verify.py).
"""
import sys, math, json, time, numpy as np
from fractions import Fraction as F
from cegar import run

def v(p, q):
    q = F(q); n = 0
    a, b = q.numerator, q.denominator
    while a % p == 0: a //= p; n += 1
    while b % p == 0: b //= p; n -= 1
    return n

def candidates(maxden=24):
    out = []
    for den in range(2, maxden + 1):
        for xn in range(1, den):
            x = F(xn, den)
            for yn in range(1, den):
                y = F(yn, den)
                s1 = x * x + 3 * y * y; s2 = (1 - x) ** 2 + 3 * y * y
                a, b = float(s2) ** .5, float(s1) ** .5
                if not (0.08 <= a <= 0.3 and 0.8 <= b <= 1.0):
                    continue
                if v(3, s1) == 0 and v(3, s2) == 0:
                    continue
                if v(2, s1) == 0 and v(2, s2) == 0:
                    continue
                out.append((den, x, y, a, b))
    seen = set(); res = []
    for c in out:
        key = (c[1], c[2])
        if key in seen: continue
        seen.add(key); res.append(c)
    return res

if __name__ == '__main__':
    cands = candidates(int(sys.argv[1]) if len(sys.argv) > 1 else 24)
    idx = [int(t) for t in sys.argv[2].split(',')] if len(sys.argv) > 2 else range(len(cands))
    om = complex(-0.5, math.sqrt(3) / 2)
    results = []
    for i in idx:
        den, x, y, a, b = cands[i]
        z = complex(float(x), float(y) * math.sqrt(3))
        seeds = [0j, 1 + 0j, z] + [om ** j for j in range(6)]
        t = time.time()
        pts, E, st, hist = run(z, k=2, seed_pts=seeds, rounds=25, batch=150, maxpts=6000, verbose=False, Rmax=6.0)
        r = dict(i=i, x=str(x), y=str(y), a=round(a, 4), b=round(b, 4), status=st, n=len(pts), e=len(E), t=round(time.time() - t, 1))
        print(r, flush=True)
        results.append(r)
        if st == 'UNSAT':
            np.save(f'twocol_unsat_{i}.npy', pts)
    json.dump(results, open('two_colour_search_%s.json' % (sys.argv[2].replace(',', '_') if len(sys.argv) > 2 else 'all'), 'w'), indent=1)
