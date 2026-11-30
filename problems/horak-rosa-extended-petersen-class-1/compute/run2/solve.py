"""Solve every orbit representative of XP(2n,S) for given k: is it (2k+1)-edge-colourable?

usage: solve.py K NPROC [MODE]
  MODE = plain (default): direct SAT encoding with colour-symmetry breaking
         (edges at vertex (0,1) get colours 0..2k in canonical order);
  MODE = refl: additionally require c(sigma e) = pi(c(e)) with sigma: x -> -x on both layers and
         pi = (1 2)(3 4)...(2k-1 2k) (a restriction: SAT gives a valid colouring; UNSAT proves nothing
         about Class 1, and then plain mode is run for that S).
Output: certs/k{K}.txt lines  "s1,s2,...,sk <colourstring>"  (canonical edge order, see xp.py)
        certs/k{K}_log.jsonl  per S: time, mode used, orbit size
Any UNSAT in plain mode is written to certs/k{K}_UNSAT.txt and its CNF dumped for DRAT proof.
"""
import sys, time, json, os
from multiprocessing import Pool
from pysat.solvers import Solver
from xp import orbits, edges, ALPH

def encode(k, E, refl=False):
    D = 2 * k + 1; n = 4 * k + 1; nv = 2 * n
    var = lambda i, c: i * D + c + 1
    inc = [[] for _ in range(nv)]
    for i, (u, v) in enumerate(E):
        inc[u].append(i); inc[v].append(i)
    cl = []
    for i in range(len(E)):
        cl.append([var(i, c) for c in range(D)])
        for c in range(D):
            for d in range(c + 1, D):
                cl.append([-var(i, c), -var(i, d)])
    for v in range(nv):
        L = inc[v]
        for c in range(D):
            cl.append([var(i, c) for i in L])          # implied (regular graph), helps propagation
            for a in range(len(L)):
                for b in range(a + 1, len(L)):
                    cl.append([-var(L[a], c), -var(L[b], c)])
    if refl:
        idx = {frozenset(e): i for i, e in enumerate(E)}
        sig = lambda v: (v // n) * n + ((-(v % n)) % n)
        pi = [0] + [c + 1 if c % 2 == 1 else c - 1 for c in range(1, D)]
        for i, (u, v) in enumerate(E):
            j = idx[frozenset((sig(u), sig(v)))]
            for c in range(D):
                cl.append([-var(i, c), var(j, pi[c])])
        # colour symmetry breaking compatible with pi: spoke 0 is sigma-fixed, any colour class
        # containing it is pi-fixed -> colour 0. (Only valid symmetry-break we use in refl mode.)
        assert E[2 * k] == (0, n)
        cl.append([var(2 * k, 0)])
    else:
        for c, i in enumerate(inc[0]):
            cl.append([var(i, c)])
    return cl, var

def solve(k, S, refl):
    E = edges(k, S); D = 2 * k + 1
    cl, var = encode(k, E, refl)
    with Solver(name='cadical195', bootstrap_with=cl) as s:
        r = s.solve(); m = s.get_model() if r else None
    if not r:
        return None, cl
    ms = set(x for x in m if x > 0)
    col = [next(c for c in range(D) if var(i, c) in ms) for i in range(len(E))]
    return col, None

def run(args):
    k, S, mode = args
    t = time.time(); used = 'plain'
    col = None
    if mode == 'refl':
        col, _ = solve(k, S, True); used = 'refl'
        if col is None:
            used = 'refl-UNSAT->plain'
    if col is None:
        col, cl = solve(k, S, False)
        if col is None:
            return dict(S=list(S), sat=False, time=time.time() - t, mode=used, cnf=cl)
    return dict(S=list(S), sat=True, time=time.time() - t, mode=used,
                cert=''.join(ALPH[c] for c in col))

if __name__ == '__main__':
    k = int(sys.argv[1]); nproc = int(sys.argv[2]); mode = sys.argv[3] if len(sys.argv) > 3 else 'plain'
    reps = orbits(k); t0 = time.time()
    os.makedirs('certs', exist_ok=True)
    jobs = [(k, S, mode) for S in sorted(reps)]
    done = set()
    certf = f'certs/k{k}.txt'
    if os.path.exists(certf):   # resume support
        for line in open(certf):
            done.add(tuple(map(int, line.split()[0].split(','))))
    jobs = [j for j in jobs if j[1] not in done]
    nsat = len(done); unsat = []; mx = (0, None)
    with Pool(nproc) as p, open(certf, 'a') as fc, open(f'certs/k{k}_log.jsonl', 'a') as fl:
        for r in p.imap_unordered(run, jobs, chunksize=1):
            S = tuple(r['S'])
            if r['sat']:
                fc.write(','.join(map(str, S)) + ' ' + r['cert'] + '\n'); fc.flush(); nsat += 1
            else:
                unsat.append(S)
                with open(f'certs/k{k}_UNSAT_{"_".join(map(str,S))}.cnf', 'w') as f:
                    cl = r['cnf']; nv = max(abs(l) for c in cl for l in c)
                    f.write(f'p cnf {nv} {len(cl)}\n')
                    for c in cl: f.write(' '.join(map(str, c)) + ' 0\n')
            fl.write(json.dumps(dict(S=S, sat=r['sat'], time=round(r['time'], 3), mode=r['mode'], orbit_size=reps[S])) + '\n'); fl.flush()
            if r['time'] > mx[0]: mx = (r['time'], S)
    print(f"k={k} n={4*k+1} orbits={len(reps)} SAT={nsat} UNSAT={unsat} new_max_time={mx[0]:.2f}s at S={mx[1]} wall={time.time()-t0:.1f}s mode={mode}", flush=True)
