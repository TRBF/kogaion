"""Analyse an UNSAT core (DIMACS) of the full/CEGAR CNF: count clauses by Dyck word type (pattern of the matching)."""
import sys, collections
m = int(sys.argv[2]); f = sys.argv[1]
inv = {}
c = 0
for i in range(1, m+1):
    for j in range(i+1, m+1):
        c += 1; inv[c] = (i, j)
cnt = collections.Counter(); tot = 0
for line in open(f):
    if line.startswith('p') or line.startswith('c'): continue
    lits = [int(x) for x in line.split()[:-1]]
    if len(lits) < 2: continue
    E = [inv[abs(l)] for l in lits]
    pts = sorted(p for e in E for p in e)
    lefts = {e[0] for e in E}
    w = ''.join('(' if p in lefts else ')' for p in pts)
    cnt[(w, 'R' if lits[0] > 0 else 'B')] += 1; tot += 1
for k, v in sorted(cnt.items(), key=lambda x: -x[1]): print(v, k)
print('total', tot)
