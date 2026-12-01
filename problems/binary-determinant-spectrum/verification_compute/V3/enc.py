"""V3 hand-written CNF encoding of: exists R in {+-1}^{n x n} with R R^T = G.
x(i,k) true <=> R[i][k] = +1.  For i<j: agree_{ijk} <-> (x_ik <-> x_jk);
#agree = (G_ij + n)/2 encoded by a hand-written Sinz sequential counter (<=k) applied
to the literals and (<= n-k) applied to the negated literals.
Symmetry breaking (sound, see report): RR^T is invariant under R -> R D P (column
negations D, column permutation P).  Given any solution R, negate columns so that row 0
is all +1, then sort columns in non-increasing lexicographic order (top row most
significant, +1 > -1); row 0 stays all +1.  So WLOG: row 0 all +1 and adjacent columns
lex-non-increasing.  No other symmetry breaking is used."""

class CNF:
    def __init__(s): s.nv = 0; s.cl = []
    def new(s): s.nv += 1; return s.nv
    def add(s, c): s.cl.append(list(c))
    def dimacs(s):
        out = ["p cnf %d %d" % (s.nv, len(s.cl))]
        out += [" ".join(map(str, c)) + " 0" for c in s.cl]
        return "\n".join(out) + "\n"

def atmost(F, lits, k):
    m = len(lits)
    if k >= m: return
    if k < 0: F.add([]); return
    if k == 0:
        for l in lits: F.add([-l])
        return
    # s[i][j] : among lits[0..i], at least j+1 are true  (j = 0..k-1)
    s = [[F.new() for _ in range(k)] for _ in range(m)]
    for i in range(m):
        F.add([-lits[i], s[i][0]])
        if i > 0:
            for j in range(k):
                F.add([-s[i-1][j], s[i][j]])
            for j in range(1, k):
                F.add([-lits[i], -s[i-1][j-1], s[i][j]])
            F.add([-lits[i], -s[i-1][k-1]])   # overflow
    # (first element cannot overflow since k>=1)

def exactly(F, lits, k):
    atmost(F, lits, k)
    atmost(F, [-l for l in lits], len(lits) - k)

def encode(G, symbreak=True):
    n = len(G); F = CNF()
    x = [[F.new() for _ in range(n)] for _ in range(n)]
    for i in range(n):
        assert G[i][i] == n
        for j in range(i+1, n):
            g = G[i][j]
            assert G[j][i] == g
            if (g + n) % 2: F.add([]); continue
            k = (g + n) // 2
            ag = []
            for c in range(n):
                a = F.new(); p, q = x[i][c], x[j][c]
                F.add([-a, -p, q]); F.add([-a, p, -q]); F.add([a, p, q]); F.add([a, -p, -q])
                ag.append(a)
            exactly(F, ag, k)
    if symbreak:
        for c in range(n): F.add([x[0][c]])
        for c in range(n-1):
            e = None  # e: columns c, c+1 equal on rows < i
            for i in range(n):
                p, q = x[i][c], x[i][c+1]
                F.add(([-e] if e else []) + [p, -q])
                if i < n-1:
                    e2 = F.new()
                    F.add(([-e] if e else []) + [-p, -q, e2])
                    F.add(([-e] if e else []) + [p, q, e2])
                    e = e2
    return F, x
