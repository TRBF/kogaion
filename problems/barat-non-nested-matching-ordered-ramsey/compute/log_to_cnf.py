"""Turn a propagator clause log into a DIMACS CNF (unit 'edge(1,m) red' + logged clauses), after independently
validating that EVERY logged clause is the clause of a genuine non-nested n-matching of K_m:
all literals same sign (positive = 'not all red', negative = 'not all blue'), n distinct edges forming a matching
with no nested pair (checked pairwise from the definition).
usage: python log_to_cnf.py n m log.txt out.cnf"""
import sys, itertools
n, m, logf, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3], sys.argv[4]
inv = {}; c = 0
for i in range(1, m+1):
    for j in range(i+1, m+1):
        c += 1; inv[c] = (i, j)
E = c
def nested(e, f):
    (i, j), (s, t) = e, f
    return (i < s < t < j) or (s < i < j < t)
cls = []
for line in open(logf):
    lits = [int(x) for x in line.split()]
    assert lits[-1] == 0; lits = lits[:-1]
    assert len(lits) == n and len(set(lits)) == n
    assert all(l > 0 for l in lits) or all(l < 0 for l in lits)
    edges = [inv[abs(l)] for l in lits]
    pts = [p for e in edges for p in e]
    assert len(set(pts)) == 2*n
    assert not any(nested(e, f) for e, f in itertools.combinations(edges, 2))
    cls.append(lits)
# unit: edge (1,m) red  <=> var false
unit = -[k for k, v in inv.items() if v == (1, m)][0]
with open(out, 'w') as f:
    f.write(f'p cnf {E} {len(cls)+1}\n{unit} 0\n')
    for l in cls: f.write(' '.join(map(str, l)) + ' 0\n')
print(f'validated {len(cls)} clauses as non-nested {n}-matching clauses; wrote {out}')
