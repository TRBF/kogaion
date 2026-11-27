"""Check SAT result: decode colouring from cadical output, verify independently (fresh enumeration)."""
import sys, itertools, json
s,k,n,c = map(int, sys.argv[1:5]); solf = sys.argv[5]
lits = set()
for line in open(solf):
    if line.startswith('v'): lits |= {int(x) for x in line.split()[1:]}
# vertex order in encoder: sorted lexicographically from stable_sets_B; re-derive independently via brute force
V = [K for K in itertools.combinations(range(n), k) if all(s <= abs(i-j) <= n-s for i,j in itertools.combinations(K,2))]
V.sort()
col = {}
for v,K in enumerate(V):
    cs = [j for j in range(c) if v*c+j+1 in lits]
    assert cs, K
    col[K] = cs[0]
bad = [(A,B) for A,B in itertools.combinations(V,2) if not set(A)&set(B) and col[A]==col[B]]
print(f"s={s} k={k} n={n}: {len(V)} vertices, colours used {len(set(col.values()))} <= {c}, conflicts {len(bad)}")
json.dump({"s":s,"k":k,"n":n,"c":c,"colouring":[[list(K),col[K]] for K in V]}, open(solf+".json","w"))
