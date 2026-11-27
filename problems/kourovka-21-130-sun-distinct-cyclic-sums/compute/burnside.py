# number of orbits of subsets of Z_n (|A|>=3) under x -> u x + g, via Burnside
import sys
from math import gcd
def orbits(n):
    tot = 0; G = 0
    for u in range(1, n):
        if gcd(u, n) != 1: continue
        for g in range(n):
            G += 1
            seen = [False]*n; cyc = []
            for x in range(n):
                if not seen[x]:
                    L = 0; y = x
                    while not seen[y]: seen[y] = True; y = (u*y+g) % n; L += 1
                    cyc.append(L)
            # count fixed subsets by size via polynomial prod (1+t^L)
            poly = [1]
            for L in cyc:
                new = [0]*(len(poly)+L)
                for i,c in enumerate(poly): new[i]+=c; new[i+L]+=c
                poly = new
            tot += sum(poly[3:])
    return tot // G
for n in map(int, sys.argv[1:]): print(n, orbits(n))
