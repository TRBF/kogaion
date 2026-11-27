#!/usr/bin/env python3
"""CNF for the induced subgraph of B_n on V = {a*j : a in [1..m], j in [1..n]} (union of the first m cascades).
Constraint: for EVERY positive integer b, the set b[n] ∩ V is rainbow (this is exactly properness of the
induced subgraph, since each edge {x,y} lies in the cascade based at gcd(x,y)).
Encoding as in gen_interval.c (ALO per vertex, AMO per colour per cascade via sequential counter,
ALO per colour for cascades fully inside V), symmetry breaking colour(i)=i for i<=n.
Usage: gen_table.py n m out.cnf   (writes out.cnf and out.cnf.map)"""
import sys
n, m, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
V = sorted({a*j for a in range(1, m+1) for j in range(1, n+1)})
idx = {v: i for i, v in enumerate(V)}
Vset = set(V)
bases = set()
for v in V:
    # divisors b of v with v/b <= n
    for j in range(1, n+1):
        if v % j == 0: bases.add(v//j)
casc = []
for b in sorted(bases):
    mem = [b*j for j in range(1, n+1) if b*j in Vset]
    if len(mem) >= 2: casc.append(mem)
nv = len(V)*n
X = lambda v, c: idx[v]*n + c + 1
clauses = []
for v in V: clauses.append([X(v, c) for c in range(n)])
for i in range(1, n+1): clauses.append([X(i, i-1)])
for mem in casc:
    k = len(mem)
    for c in range(n):
        lits = [X(x, c) for x in mem]
        if k <= 6:
            for i in range(k):
                for j in range(i+1, k): clauses.append([-lits[i], -lits[j]])
        else:
            s0 = nv; nv += k-1
            clauses.append([-lits[0], s0+1])
            for i in range(2, k):
                clauses.append([-lits[i-1], s0+i]); clauses.append([-(s0+i-1), s0+i]); clauses.append([-lits[i-1], -(s0+i-1)])
            clauses.append([-lits[k-1], -(s0+k-1)])
        if k == n: clauses.append(lits)
with open(out, 'w') as f:
    f.write(f"p cnf {nv} {len(clauses)}\n")
    for c in clauses: f.write(' '.join(map(str, c)) + ' 0\n')
with open(out + '.map', 'w') as f:
    f.write('\n'.join(map(str, V)) + '\n')
print(f"n={n} m={m} |V|={len(V)} cascades={len(casc)} full={sum(1 for c in casc if len(c)==n)} vars={nv} clauses={len(clauses)}")
