"""Positive control: random +-1 R, random signed row permutation, G = R R^T; encoding must be SAT.
Model is checked against every clause, then R extracted and R R^T == G checked exactly."""
import random, subprocess, sys, os
from enc import encode
CAD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../../tools/cadical/build/cadical")
def solve(F, x, n, fn, opts):
    open(fn, "w").write(F.dimacs())
    r = subprocess.run([CAD] + opts + [fn], capture_output=True, text=True)
    os.remove(fn)
    if r.returncode == 20: return "UNSAT", None
    assert r.returncode == 10, r.stdout[:300]
    vals = set()
    for ln in r.stdout.splitlines():
        if ln.startswith("v"): vals |= {int(t) for t in ln.split()[1:] if t != "0"}
    if not all(any(l in vals for l in c) for c in F.cl): return "BADMODEL", None
    return "SAT", [[1 if x[i][k] in vals else -1 for k in range(n)] for i in range(n)]
if __name__ == "__main__":
    random.seed(int(sys.argv[2])); N = int(sys.argv[1]); opts = sys.argv[3:]; n = 12
    from collections import Counter; tally = Counter()
    for t in range(N):
        R = [[random.choice((1, -1)) for _ in range(n)] for _ in range(n)]
        perm = list(range(n)); random.shuffle(perm); sg = [random.choice((1, -1)) for _ in range(n)]
        R = [[sg[i]*v for v in R[perm[i]]] for i in range(n)]
        G = [[sum(R[i][k]*R[j][k] for k in range(n)) for j in range(n)] for i in range(n)]
        F, x = encode(G)
        st, S = solve(F, x, n, "pc_tmp_%d.cnf" % os.getpid(), opts)
        if st == "SAT" and not all(sum(S[i][k]*S[j][k] for k in range(n)) == G[i][j] for i in range(n) for j in range(n)): st = "WRONG_R"
        tally[st] += 1
    print("opts", opts, "positive control", N, dict(tally))
