"""V3 independent witness checker. Exact determinant by Fraction Gaussian elimination
(not Bareiss, not sympy). Conjectured list parsed from lit_check.md text."""
import json, re, sys
from fractions import Fraction
ROOT = sys.argv[1]  # problem dir

def det_frac(M):
    n = len(M); a = [[Fraction(x) for x in r] for r in M]; d = Fraction(1)
    for k in range(n):
        p = next((i for i in range(k, n) if a[i][k] != 0), None)
        if p is None: return 0
        if p != k: a[k], a[p] = a[p], a[k]; d = -d
        d *= a[k][k]
        for i in range(k+1, n):
            f = a[i][k] / a[k][k]
            if f:
                for j in range(k, n): a[i][j] -= f * a[k][j]
    assert d.denominator == 1
    return int(d)

def det_laplace_mod(M, p):  # second independent check: det mod prime via elimination mod p
    n = len(M); a = [[x % p for x in r] for r in M]; d = 1
    for k in range(n):
        q = next((i for i in range(k, n) if a[i][k]), None)
        if q is None: return 0
        if q != k: a[k], a[q] = a[q], a[k]; d = -d
        d = d * a[k][k] % p; inv = pow(a[k][k], p-2, p)
        for i in range(k+1, n):
            f = a[i][k] * inv % p
            if f:
                for j in range(k, n): a[i][j] = (a[i][j] - f * a[k][j]) % p
    return d % p

txt = open(ROOT + "/lit_check.md").read()
m = re.search(r"Conjectured spectrum for 0-1 order 11.*?:\n(.*?)\n", txt, re.S)
line = m.group(1)
print("parsed line:", line)
conj = set()
for tok in re.findall(r"\[\d+,\d+\]|\d+", line):
    if tok.startswith('['):
        a, b = map(int, tok[1:-1].split(',')); conj |= set(range(a, b+1))
    else: conj.add(int(tok))
pos = sorted(x for x in conj if x > 0)
print("positive values:", len(pos), "incl 0:", 0 in conj, "max", max(conj), "gaps in [739,1457]:", sum(1 for x in range(739,1458) if x not in conj))

def check(fn):
    D = json.load(open(fn))["witnesses"]
    vals = {}
    bad = 0
    for k, w in D.items():
        B = w["B"]
        ok = len(B) == 11 and all(len(r) == 11 and set(r) <= {'0','1'} for r in B)
        if not ok: print("BAD SHAPE", fn, k); bad += 1; continue
        M = [[int(c) for c in r] for r in B]
        d = det_frac(M)
        for p in (1000003, 998244353):
            assert d % p == det_laplace_mod(M, p), (fn, k)
        if abs(d) != int(k) or ("det" in w and abs(w["det"]) != int(k)):
            print("MISMATCH", fn, k, d); bad += 1
        vals[int(k)] = d
    return vals, bad

for fn in ("witnesses_fill.json", "witnesses_ge739.json"):
    vals, bad = check(ROOT + "/compute/" + fn)
    s = set(vals)
    print(fn, "entries", len(vals), "bad", bad, "equal to conj set:", s == conj,
          "missing", sorted(conj - s)[:20], "extra", sorted(s - conj)[:20])
# symmetry: negating a row of B maps det -> -det only for +-1 matrices; for 0-1, swap two rows
print("signed: swapping two rows of B negates det, so signed spectrum = +-S; sizes 2*811+1 =", 2*len(pos)+1)
