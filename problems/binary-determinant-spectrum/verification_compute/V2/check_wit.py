"""Independent check of the claimed witness DATA (compute/witnesses_fill.json; no code reused):
each B must be 11x11 0-1 and |det B| (exact Fraction Gaussian elimination) must equal its key."""
import json, sys
from fractions import Fraction
sys.path.insert(0, '.')
from mkconj import S, expand
def det(M):
    M = [[Fraction(x) for x in r] for r in M]; n = len(M); d = Fraction(1)
    for c in range(n):
        p = next((r for r in range(c, n) if M[r][c] != 0), None)
        if p is None: return 0
        if p != c: M[c], M[p] = M[p], M[c]; d = -d
        d *= M[c][c]
        for r in range(c + 1, n):
            f = M[r][c] / M[c][c]
            if f:
                for k in range(c, n): M[r][k] -= f * M[c][k]
    return d
W = json.load(open(sys.argv[1]))['witnesses']
bad = 0; got = set()
for k, w in W.items():
    B = [[int(ch) for ch in row] for row in w['B']]
    assert len(B) == 11 and all(len(r) == 11 and set(r) <= {0, 1} for r in B)
    d = abs(det(B))
    if d != int(k): bad += 1; print('MISMATCH', k, d)
    got.add(int(d))
conj = set(expand(S[12]))
print('witnesses', len(W), 'mismatches', bad, 'covers conj exactly:', got == conj)
