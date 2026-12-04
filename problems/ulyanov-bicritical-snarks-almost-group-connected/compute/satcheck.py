"""Independent per-boundary checker (SAT).  Written separately from the automaton code.

Group elements 0..3; Z22: XOR; Z4: mod 4.  Orientation: edge (u,v) with u<v (integer
labels) is oriented u->v, i.e. f contributes +f(e) at u and -f(e) at v.
Variables x[e][a] (a in 1..3) one-hot.  For each vertex and each triple of values on its
three edges whose signed sum != b(v), a blocking clause.
"""
import itertools
import os
import subprocess
import tempfile
from pysat.solvers import Solver

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))


def gadd(group, a, b):
    return (a ^ b) if group == 'Z22' else (a + b) % 4


def gneg(group, a):
    return a if group == 'Z22' else (-a) % 4


def cnf_for(G, group, b):
    edges = sorted((min(u, v), max(u, v)) for u, v in G.edges())
    var = {}
    for i, e in enumerate(edges):
        for a in (1, 2, 3):
            var[(e, a)] = 3 * i + a
    clauses = []
    for e in edges:
        clauses.append([var[(e, 1)], var[(e, 2)], var[(e, 3)]])
        for a1, a2 in itertools.combinations((1, 2, 3), 2):
            clauses.append([-var[(e, a1)], -var[(e, a2)]])
    for v in G.nodes():
        inc = [(min(u, v), max(u, v)) for u in G[v]]
        sign = [1 if e[0] == v else -1 for e in inc]
        for vals in itertools.product((1, 2, 3), repeat=len(inc)):
            s = 0
            for sg, a in zip(sign, vals):
                s = gadd(group, s, a if sg == 1 else gneg(group, a))
            if s != b[v]:
                clauses.append([-var[(e, a)] for e, a in zip(inc, vals)])
    return edges, var, clauses


def admissible(G, group, b):
    """Return a witness f (dict edge->value) or None."""
    edges, var, clauses = cnf_for(G, group, b)
    with Solver(name='cadical153', bootstrap_with=clauses) as s:
        if not s.solve():
            return None
        m = set(l for l in s.get_model() if l > 0)
    f = {}
    for e in edges:
        for a in (1, 2, 3):
            if var[(e, a)] in m:
                f[e] = a
    return f


def check_witness(G, group, b, f):
    """Direct check that f is nowhere-zero with boundary b (same orientation convention)."""
    for e, a in f.items():
        if a not in (1, 2, 3):
            return False
    if len(f) != G.number_of_edges():
        return False
    bd = {v: 0 for v in G.nodes()}
    for (u, v), a in f.items():
        bd[u] = gadd(group, bd[u], a)
        bd[v] = gadd(group, bd[v], gneg(group, a))
    return all(bd[v] == b[v] for v in G.nodes())


def drat_certificate(G, group, b, outdir, tag):
    """Write CNF, run CaDiCaL with DRAT output, verify with drat-trim.  Returns status string."""
    edges, var, clauses = cnf_for(G, group, b)
    nv = 3 * len(edges)
    cnf = os.path.join(outdir, tag + '.cnf')
    with open(cnf, 'w') as fh:
        fh.write(f'p cnf {nv} {len(clauses)}\n')
        for c in clauses:
            fh.write(' '.join(map(str, c)) + ' 0\n')
    proof = os.path.join(outdir, tag + '.drat')
    cad = os.path.join(ROOT, 'tools', 'cadical', 'build', 'cadical')
    r = subprocess.run([cad, '-q', '--no-binary', cnf, proof], capture_output=True, text=True)
    status = 'UNSAT' if r.returncode == 20 else ('SAT' if r.returncode == 10 else 'UNKNOWN')
    if status != 'UNSAT':
        return status
    dt = os.path.join(ROOT, 'tools', 'drat-trim', 'drat-trim')
    r2 = subprocess.run([dt, cnf, proof], capture_output=True, text=True)
    ok = 's VERIFIED' in r2.stdout
    return 'UNSAT_DRAT_VERIFIED' if ok else 'UNSAT_DRAT_FAILED'
