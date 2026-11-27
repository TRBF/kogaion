"""Independent driver. Builds the factor list of Q (pinned, 'cyc0') or P' ('cyc') from the
problem definition, picks a random integer grid (different from the attempt's {0..t_i}),
computes the coefficient mod several random 62-bit primes with ./vcoef, CRTs with a
rigorous bound  |coef| <= prod|C_i| * prod_f max_grid|f|  (|phi'| >= 1 for integer grids)."""
import sys, random, math, subprocess, json
from concurrent.futures import ThreadPoolExecutor
from sympy import randprime, factorint
from sympy.ntheory.modular import crt

def factors(mode, n):
    # variables: cyc0 -> x_2..x_n are vars 0..n-2, x_1 = 0;  cyc -> x_1..x_n vars 0..n-1
    def x(i):  # i in 1..n
        i = (i-1) % n + 1
        if mode == 'cyc0':
            return {} if i == 1 else {i-2: 1}
        return {i-1: 1}
    def add(a, b, sg=1):
        r = dict(a)
        for k, v in b.items(): r[k] = r.get(k, 0) + sg*v
        return {k: v for k, v in r.items() if v}
    F = []
    lo = 2 if mode == 'cyc0' else 1
    for i in range(lo, n+1):
        for j in range(i+1, n+1):
            F.append(add(x(j), x(i), -1))          # V: x_j - x_i, i<j
    s = {i: add(x(i), x(i+1)) for i in range(1, n+1)}
    for i in range(1, n+1):
        for j in range(i+1, n+1):
            if (j-i) % n in (1, n-1): continue
            F.append(add(s[j], s[i], -1))          # s_j - s_i, non-adjacent
    return F

def coef(mode, n, t, seed=1, nprimes=None):
    F = factors(mode, n); m = len(t)
    assert all(F_ for F_ in F)
    deg = len(F); assert deg == sum(t), (deg, sum(t))
    rng = random.Random(seed)
    S = rng.sample(range(-m-3, m+4), m)
    grids = [rng.sample(S, ti+1) for ti in t]
    M = max(abs(v) for v in S)
    logb = sum(math.log2(len(g)) for g in grids) + sum(math.log2(M*sum(abs(c) for c in f.values())) for f in F)
    k = nprimes or int(logb//61) + 3
    prng = random.Random(seed*7919+n)
    primes = set()
    while len(primes) < k:
        primes.add(randprime(2**61 + prng.randrange(2**61), 2**62))
    primes = sorted(primes)
    def inp(p):
        s = [f"{p} {m} {len(F)}"]
        for g in grids: s.append(f"{len(g)} " + " ".join(map(str, g)))
        for f in F: s.append(f"{len(f)} " + " ".join(f"{a} {b}" for a, b in f.items()))
        return "\n".join(s) + "\n"
    with ThreadPoolExecutor(4) as ex:
        rs = list(ex.map(lambda p: int(subprocess.run(['./vcoef'], input=inp(p), capture_output=True, text=True, check=True).stdout), primes))
    v, Mod = crt(primes, rs); v = int(v); Mod = int(Mod)
    if v > Mod//2: v -= Mod
    assert math.log2(Mod) > logb + 1
    return v

if __name__ == '__main__':
    mode = sys.argv[1]; n = int(sys.argv[2]); t = tuple(map(int, sys.argv[3:]))
    v = coef(mode, n, t); print(mode, n, t, v, dict(factorint(abs(v))) if v else 0, flush=True)
