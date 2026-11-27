"""Structure of maximal orbits: rank of the relation lattice and the torsion group (odd parts of SNF diagonal).
usage: python maxstats.py orbits.txt"""
import sys, collections
from realise import snf_V, odd_part
fn = sys.argv[1]
lines = open(fn).read().splitlines()
n = int(lines[0].split('n=')[1].split()[0])
cnt = collections.Counter(); ex = {}
for l in lines[1:]:
    p = l.split()
    if p[3] != '1':
        continue
    rels = [tuple(map(int, t)) for t in p[4:]]
    M = []
    for (a, b, c, d) in rels:
        v = [0]*n; v[a] += 1; v[b] += 1; v[c] -= 1; v[d] -= 1; M.append(v)
    dg, V = snf_V(M, n)
    rank = sum(1 for x in dg if x)
    tors = tuple(sorted(odd_part(x) for x in dg if x and odd_part(x) > 1))
    key = (rank, tors)
    cnt[key] += 1
    ex.setdefault(key, int(p[2]))
print(f"{fn}: maximal orbits by (lattice rank, odd torsion invariants) [n-1={n-1}]:")
for k, v in sorted(cnt.items()):
    print(f"  rank={k[0]} torsion={k[1]}: {v} orbits")
