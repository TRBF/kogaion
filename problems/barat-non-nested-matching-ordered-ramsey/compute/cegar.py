"""CEGAR: decide if a 2-colouring of E(K_m) with no monochromatic non-nested n-matching exists.
usage: python cegar.py n m [K]
Var for edge (i,j) true = colour 1 (blue), false = colour 0 (red).
Symmetry breaking (colour swap only): edge (1,m) is red.
Writes out/n{n}_m{m}.json with result; if UNSAT, writes out/n{n}_m{m}.cnf (all clauses used)."""
import sys, json, random, time, os
from pysat.solvers import Solver
from nn import *
n, m = int(sys.argv[1]), int(sys.argv[2])
K = int(sys.argv[3]) if len(sys.argv) > 3 else 30
SYMX = int(sys.argv[4]) if len(sys.argv) > 4 else 1  # also add reversed matching and both colours
random.seed(12345)
idx = edge_index(m)
os.makedirs('out', exist_ok=True)
t0 = time.time()
s = Solver(name='cadical195')
sym = [-idx[(1, m)]]
s.add_clause(sym)
clauses = []  # list of (matching, colour)
seen = set()
it = 0
tsolve = 0.0
while True:
    it += 1
    _t = time.time()
    if not s.solve():
        tsolve += time.time()-_t
        break
    tsolve += time.time()-_t
    model = set(l for l in s.get_model() if l > 0)
    col = {e: (1 if v in model else 0) for e, v in idx.items()}
    adj = colour_classes(m, col)
    added = 0
    for c in (0, 1):
        a = [set(x) for x in adj[c]]
        for _ in range(K):
            M = find_nn_matching_c(m, n, a)
            if M is None:
                break
            M = tuple(sorted(tuple(sorted(e)) for e in M))
            if (M, c) not in seen:
                added += 1
                Mr = tuple(sorted(tuple(sorted((m+1-a, m+1-b))) for a, b in M))
                for MM in ((M, Mr) if SYMX else (M,)):
                    for cc in ((0, 1) if SYMX else (c,)):
                        if (MM, cc) in seen: continue
                        seen.add((MM, cc))
                        lits = [(-idx[e] if cc == 1 else idx[e]) for e in MM]
                        # red (var false): clause "not all red" = OR var ; blue: OR -var
                        s.add_clause(lits); clauses.append((MM, cc))
            i, j = random.choice(M)
            a[i].discard(j); a[j].discard(i)
    if added == 0:
        final_col = col
        break  # colouring with no mono matching
    if it % 50 == 0:
        print(f'it {it} clauses {len(clauses)} t {time.time()-t0:.1f} solve {tsolve:.1f}', flush=True)
res = {'n': n, 'm': m, 'iterations': it, 'num_clauses': len(clauses), 'time_s': time.time()-t0}
if added == 0 and it > 0 and s.get_model() is not None and len(clauses) >= 0 and s.solve():
    pass
# determine status
status = added == 0
if status:
    col = final_col
    adj = colour_classes(m, col)
    assert all(find_nn_matching(m, n, adj[c]) is None for c in (0, 1))
    res['status'] = 'SAT'
    res['colouring_blue_edges'] = sorted([list(e) for e, c in col.items() if c == 1])
else:
    res['status'] = 'UNSAT'
    with open(f'out/n{n}_m{m}.cnf', 'w') as f:
        f.write(f'p cnf {len(idx)} {len(clauses)+1}\n')
        f.write(' '.join(map(str, sym)) + ' 0\n')
        for M, c in clauses:
            f.write(' '.join(str(-idx[e] if c == 1 else idx[e]) for e in M) + ' 0\n')
    with open(f'out/n{n}_m{m}_matchings.json', 'w') as f:
        json.dump({'n': n, 'm': m, 'var_of_edge': 'edges (i,j) i<j in lex order numbered from 1; var true=blue',
                   'symmetry_unit': 'edge (1,m) red',
                   'clauses': [{'matching': [list(e) for e in M], 'colour': ['red', 'blue'][c]} for M, c in clauses]}, f)
res['time_s'] = time.time()-t0; res['solve_time_s'] = tsolve
json.dump(res, open(f'out/n{n}_m{m}.json', 'w'))
print({k: v for k, v in res.items() if k != 'colouring_blue_edges'})
