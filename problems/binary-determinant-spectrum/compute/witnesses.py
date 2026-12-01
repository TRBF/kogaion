"""Extract explicit witnesses (11x11 0-1 matrices) for every value v >= T found among
Gram candidates that lies in the conjectured spectrum, by running ./decomp (node-limited)
on candidates of that value until one decomposes.

usage: python witnesses.py T conjfile outjson
"""
import sys, json, subprocess, os, tempfile
from conj import CONJ

N = 12


def to01(R):
    """normalize +-1 R so that first row and first column are +1; return the 11x11 0-1
    matrix B with |det B| = |det R| / 2^11  (B_ij = (1 - R'_{i+1,j+1})/2)."""
    R = [r[:] for r in R]
    for c in range(N):
        if R[0][c] < 0:
            for i in range(N):
                R[i][c] = -R[i][c]
    for i in range(N):
        if R[i][0] < 0:
            R[i] = [-e for e in R[i]]
    return [[(1 - R[i][j]) // 2 for j in range(1, N)] for i in range(1, N)]


def det_exact(M):
    from fractions import Fraction
    n = len(M)
    a = [[Fraction(e) for e in r] for r in M]
    d = Fraction(1)
    for k in range(n):
        p = next((i for i in range(k, n) if a[i][k] != 0), None)
        if p is None:
            return 0
        if p != k:
            a[k], a[p] = a[p], a[k]; d = -d
        d *= a[k][k]
        for i in range(k + 1, n):
            f = a[i][k] / a[k][k]
            for j in range(k, n):
                a[i][j] -= f * a[k][j]
    return int(d)


def main():
    T = int(sys.argv[1]); conjf = sys.argv[2]; outj = sys.argv[3]
    byv = {}
    for line in open(conjf):
        v = int(line.split(None, 1)[0])
        if v >= T and v in CONJ:
            lst = byv.setdefault(v, [])
            if len(lst) < 400:
                lst.append(line)
    res = {}
    here = os.path.dirname(os.path.abspath(__file__))
    for v in sorted(byv):
        with tempfile.TemporaryDirectory() as td:
            fin = os.path.join(td, "in.txt"); fout = os.path.join(td, "out.txt")
            open(fin, "w").writelines(byv[v])
            subprocess.run([os.path.join(here, "decomp"), "12", fin, fout, "3000000"], check=True)
            for l in open(fout):
                p = l.split()
                if p[2] == "DECOMP":
                    R = [[1 if ch == "+" else -1 for ch in row] for row in p[4].split("/")]
                    B = to01(R)
                    d = det_exact(B)
                    assert abs(d) == v, (v, d)
                    res[v] = {"B": ["".join(map(str, r)) for r in B], "det": d}
                    break
        print(v, "found" if v in res else "NOT FOUND (node limit)", flush=True)
    json.dump({"T": T, "witnesses": {str(k): res[k] for k in sorted(res)},
               "values_without_witness": [v for v in sorted(byv) if v not in res]},
              open(outj, "w"), indent=1)


if __name__ == "__main__":
    main()
