"""SAT encoding: find a total order of a finite set S of integers with no monotone
k-AP (default k=4), subject to extra precedence constraints.

Variables: for x<y in S (numerically), v(x,y) true  <=>  x is listed before y.
Monotone k-AP (a, a+d, ..., a+(k-1)d), d>0: forbid all-forward and all-backward chains
of consecutive terms.  Transitivity (no 3-cycles) is added lazily (CEGAR): solve,
look for 3-cycles in the model tournament, add the two transitivity clauses of each
offending triple, repeat.  UNSAT with a subset of transitivity clauses is UNSAT of the
full problem, so the UNSAT answers are sound; a SAT answer is only returned when the
tournament is acyclic, and is then re-verified by tools/ap4.py.
"""
import sys, time, itertools
import numpy as np
from pysat.solvers import Solver

sys.path.insert(0, __file__.rsplit('/', 1)[0])
from ap4 import find_4aps, find_4aps_brute


class OrderSAT:
    def __init__(self, S, k=4, solver='cadical195', full_trans=False):
        self.S = sorted(S)
        self.idx = {x: i for i, x in enumerate(self.S)}
        n = self.n = len(self.S)
        self.k = k
        self.vid = np.zeros((n, n), dtype=np.int64)
        c = 0
        for i in range(n):
            for j in range(i + 1, n):
                c += 1
                self.vid[i, j] = c
        self.nvars = c
        self.clauses = []
        self.solver_name = solver
        self.trans_added = set()
        Sset = set(self.S)
        # AP clauses
        for a in self.S:
            for d in range(1, (self.S[-1] - a) // (k - 1) + 1):
                terms = [a + t * d for t in range(k)]
                if all(x in Sset for x in terms):
                    fw = [self.B(terms[t], terms[t + 1]) for t in range(k - 1)]
                    self.clauses.append([-l for l in fw])
                    self.clauses.append(fw)
        if full_trans:
            for i, j, l in itertools.combinations(range(n), 3):
                self._trans(i, j, l)

    def B(self, x, y):
        """literal: x listed before y"""
        i, j = self.idx[x], self.idx[y]
        return int(self.vid[i, j]) if i < j else -int(self.vid[j, i])

    def Bi(self, i, j):
        return int(self.vid[i, j]) if i < j else -int(self.vid[j, i])

    def _trans(self, i, j, l):
        key = tuple(sorted((i, j, l)))
        if key in self.trans_added:
            return
        self.trans_added.add(key)
        i, j, l = key
        # forbid cycles i->j->l->i and i->l->j->i
        self.clauses.append([-self.Bi(i, j), -self.Bi(j, l), -self.Bi(l, i)])
        self.clauses.append([-self.Bi(i, l), -self.Bi(l, j), -self.Bi(j, i)])

    def before(self, x, y):
        self.clauses.append([self.B(x, y)])

    def add(self, cl):
        self.clauses.append(cl)

    def solve(self, time_limit=None, verbose=False, assumptions=()):
        t0 = time.time()
        s = Solver(name=self.solver_name, bootstrap_with=self.clauses)
        nadded = len(self.clauses)
        rounds = 0
        while True:
            rounds += 1
            ok = s.solve(assumptions=list(assumptions))
            if not ok:
                s.delete()
                self.stats = dict(rounds=rounds, trans=len(self.trans_added), time=time.time() - t0)
                return None
            model = s.get_model()
            mv = np.zeros(self.nvars + 1, dtype=bool)
            m = np.array(model[:self.nvars])
            mv[np.abs(m)] = m > 0
            A = np.zeros((self.n, self.n), dtype=bool)
            iu = np.triu_indices(self.n, 1)
            vals = mv[self.vid[iu]]
            A[iu] = vals
            A[(iu[1], iu[0])] = ~vals
            # A[i,j]: i before j.  3-cycles i->j->l->i
            Ai = A.astype(np.int32)
            P = (Ai @ Ai) * Ai.T   # P[i,l] = #j with i->j->l, and l->i
            bad = np.argwhere(P > 0)
            if len(bad) == 0:
                order = sorted(range(self.n), key=lambda i: -A[i].sum())
                seq = [self.S[i] for i in order]
                s.delete()
                self.stats = dict(rounds=rounds, trans=len(self.trans_added), time=time.time() - t0)
                return seq
            # add transitivity for many offending triples (one j per pair)
            newc = 0
            for i, l in bad:
                js = np.nonzero(A[i] & A[:, l])[0]
                for j in js[:3]:
                    before = len(self.trans_added)
                    self._trans(int(i), int(j), int(l))
                    newc += len(self.trans_added) - before
            # also add all transitivity triples on the rows with most cycles (cheap heuristic)
            for cl in self.clauses[nadded:]:
                s.add_clause(cl)
            nadded = len(self.clauses)
            if verbose:
                print(f"  round {rounds}: {len(bad)} bad pairs, +{newc} triples, total {len(self.trans_added)}, {time.time()-t0:.1f}s", flush=True)
            if time_limit and time.time() - t0 > time_limit:
                s.delete()
                self.stats = dict(rounds=rounds, trans=len(self.trans_added), time=time.time() - t0, timeout=True)
                return 'TIMEOUT'

    def write_cnf(self, path):
        with open(path, 'w') as f:
            f.write(f"p cnf {self.nvars} {len(self.clauses)}\n")
            for cl in self.clauses:
                f.write(' '.join(map(str, cl)) + ' 0\n')


def verify(seq, k=4):
    a = find_4aps(seq, k, limit=1)
    return not a
