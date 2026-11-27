"""Exact re-verification of a (float-found) non-k-colourable point set in Q(sqrt-d).

usage: exact_verify.py pts.npy d s1 s2 k outprefix [maxden]
  T has squared sides {1, s1, s2} (exact rationals).
Steps
 1. reconstruct each point as (X, Y) rationals with point = X + Y*sqrt(-d)
    (Fraction.limit_denominator); points whose reconstruction is not within 1e-9
    are dropped.
 2. candidate triples from the float search are kept only if their EXACT squared
    side lengths are exactly {1, s1, s2} as a multiset (SSS => congruent to T).
 3. SAT (CaDiCaL 1.9.5 and Glucose 4, independently) on the exact hypergraph;
    greedy minimisation; DRAT proof from CaDiCaL checked with drat-trim.
 4. writes <outprefix>.json (exact coordinates + triples) and <outprefix>.cnf/.drat
"""
import sys, json, subprocess, numpy as np, math, os
from fractions import Fraction as F
from core import find_copies, solve, prune_degree, cnf_colouring

def main():
    path, d, s1, s2, k, out = sys.argv[1], int(sys.argv[2]), F(sys.argv[3]), F(sys.argv[4]), int(sys.argv[5]), sys.argv[6]
    maxden = int(sys.argv[7]) if len(sys.argv) > 7 else 10 ** 6
    pts = np.load(path)
    sd = math.sqrt(d)
    ex = []
    keep = []
    for i, p in enumerate(pts):
        X = F(p.real).limit_denominator(maxden); Y = F(p.imag / sd).limit_denominator(maxden)
        if abs(float(X) - p.real) < 1e-9 and abs(float(Y) * sd - p.imag) < 1e-9:
            ex.append((X, Y)); keep.append(i)
    pts = pts[keep]
    print('points reconstructed exactly:', len(ex), '/', len(keep) if keep else 0)
    # float candidate triples (any placement) -- generic search via all three side lengths
    x = (1 + s1 - s2) / 2  # Re z for |z|^2 = s1, |1-z|^2 = s2
    zc = complex(float(x), math.sqrt(float(s1 - x * x)))
    E = find_copies(pts, zc)
    target = sorted([F(1), s1, s2])
    def d2(a, b):
        return (a[0] - b[0]) ** 2 + d * (a[1] - b[1]) ** 2
    good = []
    for (a, b, c) in E.tolist():
        if sorted([d2(ex[a], ex[b]), d2(ex[b], ex[c]), d2(ex[a], ex[c])]) == target:
            good.append((a, b, c))
    print('float triples', len(E), 'exactly verified congruent copies', len(good))
    good = np.array(good, dtype=np.int64).reshape(-1, 3)
    n = len(ex)
    st1, _ = solve(n, good, k, timeout=600, solver='cadical195')
    st2, _ = solve(n, good, k, timeout=600, solver='glucose4')
    print('k =', k, 'cadical195:', st1, ' glucose4:', st2)
    if st1 != 'UNSAT':
        return
    # minimise: prune + greedy deletion
    from core import minimize_unsat
    kv = minimize_unsat(n, good, k, timeout=60)
    sub = set(kv.tolist())
    E2 = np.array([e for e in good.tolist() if set(e) <= sub])
    remap = {v: i for i, v in enumerate(sorted(sub))}
    E2 = np.array([[remap[a] for a in e] for e in E2.tolist()])
    ex2 = [ex[v] for v in sorted(sub)]
    n2 = len(ex2)
    print('minimised to', n2, 'points', len(E2), 'triples')
    # recheck exactness on the minimised set
    for (a, b, c) in E2.tolist():
        assert sorted([d2(ex2[a], ex2[b]), d2(ex2[b], ex2[c]), d2(ex2[a], ex2[c])]) == target
    stA, _ = solve(n2, E2, k, timeout=600, solver='cadical195')
    stB, _ = solve(n2, E2, k, timeout=600, solver='glucose4')
    stC, _ = solve(n2, E2, k, timeout=600, solver='minisat22')
    print('minimised: cadical195', stA, 'glucose4', stB, 'minisat22', stC)
    cls = cnf_colouring(n2, E2, k, symbreak=True)
    nv = n2 * k
    with open(out + '.cnf', 'w') as f:
        f.write(f'p cnf {nv} {len(cls)}\n')
        for c in cls:
            f.write(' '.join(map(str, c)) + ' 0\n')
    from pysat.solvers import Solver
    s = Solver(name='cadical195', bootstrap_with=cls, with_proof=True)
    assert s.solve() is False
    pr = s.get_proof(); s.delete()
    with open(out + '.drat', 'w') as f:
        f.write('\n'.join(pr) + '\n')
    r = subprocess.run([os.path.join(os.path.dirname(os.path.abspath(__file__)), 'bin', 'drat-trim'), out + '.cnf', out + '.drat'],
                       capture_output=True, text=True, timeout=600)
    verdict = [l for l in r.stdout.splitlines() if 'VERIFIED' in l or 'NOT' in l]
    print('drat-trim:', verdict)
    json.dump(dict(field=f'Q(sqrt(-{d}))', point_format='[X, Y] means X + Y*sqrt(-%d)' % d,
                   T_squared_sides=[str(t) for t in target], colours=k,
                   points=[[str(a), str(b)] for a, b in ex2], triples=E2.tolist(),
                   sat=dict(cadical195=stA, glucose4=stB, minisat22=stC), drat=verdict),
              open(out + '.json', 'w'), indent=0)

if __name__ == '__main__':
    main()
