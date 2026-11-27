"""Enumerate 'ear-perfect' cliques of the Kneser graph KG(T_N): sets of pairwise diagonal-disjoint
triangulations whose union contains every ear diagonal {i,i+2} (necessarily exactly once)."""
import tri, sys
def ear_perfect_cliques(N):
    D, T = tri.triangulations(N); E = tri.ears(N)
    earmask = sum(1 << e for e in E)
    by_ear = {e: [k for k, m in enumerate(T) if m >> e & 1] for e in E}
    out = []
    def rec(used, cl):
        miss = earmask & ~used
        if not miss: out.append(tuple(sorted(cl))); return
        e = (miss & -miss).bit_length() - 1
        for k in by_ear[e]:
            if T[k] & used == 0 and (not cl or True):
                rec(used | T[k], cl + [k])
    rec(0, [])
    out = sorted(set(out))
    return D, T, out
if __name__ == "__main__":
    N = int(sys.argv[1]); D, T, C = ear_perfect_cliques(N)
    from collections import Counter
    print(N, len(T), "ear-perfect cliques:", len(C), Counter(map(len, C)))
    cov = Counter(k for c in C for k in c); print("uncovered vertices:", len(T) - len(cov))
