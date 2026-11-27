# Independent orbit counts of k-subsets under Aff(G) = translations x automorphisms (brute force)
import itertools, sys
def run(mods, kmax):
    G = list(itertools.product(*[range(m) for m in mods])); N = len(G)
    add = lambda a, b: tuple((x + y) % m for x, y, m in zip(a, b, mods))
    def smul(c, x): 
        r = tuple(0 for _ in mods)
        for _ in range(c): r = add(r, x)
        return r
    gens = [tuple(1 if j == i else 0 for j in range(len(mods))) for i in range(len(mods))]
    def order(x):
        k, y = 1, x
        while any(y): y = add(y, x); k += 1
        return k
    auts = []
    cands = [[x for x in G if mods[i] % order(x) == 0] for i in range(len(mods))]
    for imgs in itertools.product(*cands):
        f = {}
        for g in G:
            y = tuple(0 for _ in mods)
            for c, im in zip(g, imgs): y = add(y, smul(c, im))
            f[g] = y
        if len(set(f.values())) == N: auts.append(f)
    res = {}
    for k in range(3, kmax + 1):
        seen = set(); orbits = 0
        for A in itertools.combinations(G, k):
            if frozenset(A) in seen: continue
            orbits += 1
            for f in auts:
                B = [f[a] for a in A]
                for t in G: seen.add(frozenset(add(b, t) for b in B))
        res[k] = orbits
    print(mods, "|Aut|=", len(auts), res)
for mods, kmax in [((3, 3), 9), ((5, 5), 4), ((3, 15), 3), ((7, 7), 3), ((3, 9), 4)]:
    run(mods, kmax)
