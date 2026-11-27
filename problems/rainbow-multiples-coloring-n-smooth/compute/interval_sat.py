#!/usr/bin/env python3
"""SAT model: n-colour the n-smooth integers in [1..N] so that every (partial) cascade
{a, 2a, ..., ka}, k = min(n, N//a), is rainbow.  (Non-smooth integers form disjoint
isomorphic copies of smaller instances, so they can be dropped.)
Symmetry breaking: colour(i) = i for i = 1..n (cascade at 1 is rainbow, colours are interchangeable).
Encoding: x[v,c]; ALO per vertex; per cascade per colour AMO (pairwise if k<=6 else sequential counter);
for full cascades (k==n) also ALO per colour (redundant, helps propagation).
Usage: interval_sat.py n N [--cnf out.cnf] [--solve SOLVER] [--timeout s] [--model out.json]
"""
import sys, argparse, json, time
def smooth_upto(n, N):
    lpf = list(range(N+1))
    for p in range(2, int(N**0.5)+1):
        if lpf[p] == p:
            for q in range(p*p, N+1, p):
                if lpf[q] == q: lpf[q] = p
    # largest prime factor
    big = [1]*(N+1)
    for m in range(2, N+1):
        p = lpf[m]; big[m] = max(p, big[m//p])
    return [m for m in range(1, N+1) if big[m] <= n]
def build(n, N, emit):
    S = smooth_upto(n, N); idx = {v:i for i,v in enumerate(S)}
    nv = [len(S)*n]
    def X(v, c): return idx[v]*n + c + 1  # c in 0..n-1
    def new():
        nv[0] += 1; return nv[0]
    for v in S: emit([X(v,c) for c in range(n)])
    for i in range(1, min(n, N)+1): emit([X(i, i-1)])
    ncl = 0
    for a in S:
        k = min(n, N//a)
        if k < 2: continue
        mem = [a*j for j in range(1, k+1)]
        for c in range(n):
            lits = [X(m, c) for m in mem]
            if k <= 6:
                for i in range(k):
                    for j in range(i+1, k): emit([-lits[i], -lits[j]])
            else:  # sequential counter AMO
                s = [new() for _ in range(k-1)]
                emit([-lits[0], s[0]])
                for i in range(1, k-1):
                    emit([-lits[i], s[i]]); emit([-s[i-1], s[i]]); emit([-lits[i], -s[i-1]])
                emit([-lits[k-1], -s[k-2]])
            if k == n: emit(lits)
    return S, nv[0]
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('n', type=int); ap.add_argument('N', type=int)
    ap.add_argument('--cnf'); ap.add_argument('--solve'); ap.add_argument('--model')
    a = ap.parse_args()
    t0 = time.time()
    if a.cnf:
        clauses = []
        S, nv = build(a.n, a.N, clauses.append)
        with open(a.cnf, 'w') as f:
            f.write(f"p cnf {nv} {len(clauses)}\n")
            for c in clauses: f.write(' '.join(map(str, c)) + ' 0\n')
        print(f"n={a.n} N={a.N} smooth={len(S)} vars={nv} clauses={len(clauses)} written {a.cnf} ({time.time()-t0:.1f}s)", flush=True)
    if a.solve:
        from pysat.solvers import Solver
        s = Solver(name=a.solve)
        S, nv = build(a.n, a.N, s.add_clause)
        t1 = time.time()
        r = s.solve()
        print(f"n={a.n} N={a.N} smooth={len(S)} result={'SAT' if r else 'UNSAT'} build={t1-t0:.1f}s solve={time.time()-t1:.1f}s", flush=True)
        if r and a.model:
            m = set(l for l in s.get_model() if l > 0)
            col = {}
            for i, v in enumerate(S):
                cs = [c for c in range(a.n) if i*a.n + c + 1 in m]
                col[v] = cs[0] + 1
            json.dump({'n': a.n, 'N': a.N, 'colour': col}, open(a.model, 'w'))
if __name__ == '__main__': main()
