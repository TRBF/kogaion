"""Independent (SAT-based) decomposition check: is G = R R^T for some +-1 matrix R?

Different code path from src/decomp.c (does not share any code).
Encoding: x[i][c] true <=> R[i][c] = +1.  Row 0 is fixed to all +1 (column negation
preserves R R^T).  For i<j: #{c : R[i][c] == R[j][c]} = (n + G[i][j]) / 2, encoded
with agreement variables y = XNOR(x_ic, x_jc) and a pysat cardinality "equals"
constraint.  Symmetry breaking (sound because column permutations preserve R R^T and
row 0 is constant): columns are in non-increasing lexicographic order as vectors
(R[1][c], ..., R[n-1][c]) with + > -.
SAT solver: CaDiCaL 1.5.3 (bundled with python-sat).

usage: python sat_decomp.py n infile outfile [limit]
  infile lines: v g12 g13 g23 ... ; output: idx v SAT/UNSAT seconds
"""
import sys, time
from pysat.formula import CNF, IDPool
from pysat.card import CardEnc, EncType
from pysat.solvers import Solver


def build(n, G):
    pool = IDPool()
    x = [[pool.id(("x", i, c)) for c in range(n)] for i in range(n)]
    cnf = CNF()
    for c in range(n):
        cnf.append([x[0][c]])
    for i in range(n):
        for j in range(i + 1, n):
            k2 = n + G[i][j]
            if k2 % 2 or k2 < 0 or k2 > 2 * n:
                return None, None
            k = k2 // 2
            ys = []
            for c in range(n):
                y = pool.id(("y", i, j, c))
                a, b = x[i][c], x[j][c]
                # y <-> (a <-> b)
                cnf.extend([[-y, -a, b], [-y, a, -b], [y, a, b], [y, -a, -b]])
                ys.append(y)
            enc = CardEnc.equals(lits=ys, bound=k, vpool=pool, encoding=EncType.seqcounter)
            cnf.extend(enc.clauses)
    # lex: column c >= column c+1 over rows 1..n-1 (true > false)
    for c in range(n - 1):
        # e_r: columns c and c+1 equal on rows 1..r ; e_0 = true
        prev = None
        for r in range(1, n):
            a, b = x[r][c], x[r][c + 1]
            # if equal so far then a >= b, i.e. not (not a and b)
            if prev is None:
                cnf.append([a, -b])
            else:
                cnf.append([-prev, a, -b])
            e = pool.id(("e", c, r))
            # e -> prev and (a <-> b)  (only the direction needed for soundness of the lex constraint)
            if prev is not None:
                cnf.append([-e, prev])
            cnf.extend([[-e, -a, b], [-e, a, -b]])
            # (prev and a<->b) -> e
            base = [] if prev is None else [-prev]
            cnf.append(base + [a, b, e])
            cnf.append(base + [-a, -b, e])
            prev = e
    return cnf, x


def main():
    n = int(sys.argv[1]); inf = sys.argv[2]; outf = sys.argv[3]
    lim = int(sys.argv[4]) if len(sys.argv) > 4 else None
    out = open(outf, "w")
    idx = 0
    for line in open(inf):
        if line.startswith("#"):
            continue
        if lim is not None and idx >= lim:
            break
        p = list(map(int, line.split()))
        v = p[0]
        G = [[n if i == j else 0 for j in range(n)] for i in range(n)]
        t = 1
        for j in range(1, n):
            for i in range(j):
                G[i][j] = G[j][i] = p[t]; t += 1
        t0 = time.time()
        cnf, x = build(n, G)
        if cnf is None:
            res = "UNSAT"
        else:
            with Solver(name="cadical153", bootstrap_with=cnf.clauses) as s:
                sat = s.solve()
                res = "SAT" if sat else "UNSAT"
                if sat:
                    m = set(l for l in s.get_model() if l > 0)
                    R = [[1 if x[i][c] in m else -1 for c in range(n)] for i in range(n)]
                    for i in range(n):
                        for j in range(n):
                            assert sum(R[i][c] * R[j][c] for c in range(n)) == G[i][j]
                    res += " " + "/".join("".join("+" if e > 0 else "-" for e in r) for r in R)
        out.write("%d %d %s %.3f\n" % (idx, v, res.split()[0] if res.startswith("UNSAT") else res, time.time() - t0))
        out.flush()
        idx += 1


if __name__ == "__main__":
    main()
