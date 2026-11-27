"""Fully independent check: direct expansion of the product of linear forms, keeping only
monomials with exponents <= target (exact integers). Small n only."""
import sys
from vdriver import factors
def coef_direct(mode, n, t):
    F = factors(mode, n); m = len(t)
    cur = {tuple([0]*m): 1}
    for f in F:
        new = {}
        for mon, c in cur.items():
            for v, a in f.items():
                if mon[v] < t[v]:
                    mm = list(mon); mm[v] += 1; mm = tuple(mm)
                    new[mm] = new.get(mm, 0) + c*a
        cur = {k: v for k, v in new.items() if v}
    return cur.get(tuple(t), 0)
if __name__ == '__main__':
    mode = sys.argv[1]; n = int(sys.argv[2]); t = tuple(map(int, sys.argv[3:]))
    print(mode, n, t, coef_direct(mode, n, t))
