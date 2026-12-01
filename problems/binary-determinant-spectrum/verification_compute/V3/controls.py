"""(a) negative control n=10, v=132 (known gap of 0-1 order 9): expect UNSAT (DRAT checked).
(b) positive control from the same enumerator's conjectured-value candidates at T=739:
    for each of the 73 conjectured values >= 739, try random candidates until one is SAT
    (model checked against all clauses, R extracted, RR^T = G and |det R| = v 2^11 verified)."""
import json, sys, os, random, subprocess
from collections import defaultdict
from enc import encode
from posctl import solve, CAD
from fractions import Fraction
HERE = os.path.dirname(os.path.abspath(__file__)); DT = os.path.join(HERE, "../../../../tools/drat-trim/drat-trim")
OUT = os.path.join(HERE, "../../compute/out/")
def parse(ln, n):
    p = list(map(int, ln.split())); G = [[n if i == j else 0 for j in range(n)] for i in range(n)]; k = 1
    for j in range(1, n):
        for i in range(j): G[i][j] = G[j][i] = p[k]; k += 1
    return p[0], G
def det(M):
    n = len(M); a = [[Fraction(x) for x in r] for r in M]; d = Fraction(1)
    for k in range(n):
        q = next((i for i in range(k, n) if a[i][k] != 0), None)
        if q is None: return 0
        if q != k: a[k], a[q] = a[q], a[k]; d = -d
        d *= a[k][k]
        for i in range(k+1, n):
            f = a[i][k]/a[k][k]
            for j in range(k, n): a[i][j] -= f*a[k][j]
    return int(d)
res = {"neg10": [], "pos12": {}}
for ln in open(OUT + "t10_v132.txt"):
    v, G = parse(ln, 10); F, x = encode(G)
    open("c10.cnf", "w").write(F.dimacs())
    r = subprocess.run([CAD, "-q", "c10.cnf", "c10.drat"], capture_output=True, text=True)
    d = subprocess.run([DT, "c10.cnf", "c10.drat", "-w"], capture_output=True, text=True).stdout if r.returncode == 20 else ""
    res["neg10"].append((v, r.returncode, "s VERIFIED" in d))
    for f in ("c10.cnf", "c10.drat"): os.remove(f)
print("neg10", res["neg10"], flush=True)
byv = defaultdict(list)
for ln in open(OUT + "t12_739.conj.txt"):
    byv[int(ln.split(None, 1)[0])].append(ln)
random.seed(5)
for v in sorted(byv):
    L = byv[v]; random.shuffle(L); tries = 0; found = False
    for ln in L[:60]:
        tries += 1; _, G = parse(ln, 12); F, x = encode(G)
        st, R = solve(F, x, 12, "c12.cnf", ["-q", "--plain"])
        if st == "SAT":
            assert all(sum(R[i][k]*R[j][k] for k in range(12)) == G[i][j] for i in range(12) for j in range(12))
            assert abs(det(R)) == v * 2**11
            found = True; break
    res["pos12"][v] = (len(L), tries, found)
    print(v, len(L), tries, found, flush=True)
json.dump(res, open("controls.json", "w"))
print("values with SAT witness:", sum(1 for t in res["pos12"].values() if t[2]), "/", len(res["pos12"]))
