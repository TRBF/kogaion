"""Naive transplant of Ho's recursive Extend to Z (2-adic order <| on Z = two's complement).
Base case: max|P| <= 1  -> P followed by remaining targets in reverse <| order.
Cover rule (Ho: odd targets x < h): odd-frame targets {x : |2x+1| <= 2h+1}, h = max|E|  ("two-sided cover").
We then check the produced finite prefixes for monotone 4-APs and record their sign/parity pattern."""
import sys, functools
from lib import tri, mono4
sys.setrecursionlimit(100000)
cmp = lambda a, b: -1 if tri(a, b) else 1
def rev_tri(S): return sorted(S, key=functools.cmp_to_key(cmp), reverse=True)

def extend(P, T, cover):
    m = max((abs(x) for x in P), default=0)
    if m <= 1:
        rest = [x for x in rev_tri(set(T)) if x not in P]
        return list(P) + rest
    P0 = [x // 2 for x in P if x % 2 == 0]
    P1 = [(x - 1) // 2 for x in P if x % 2 != 0]
    T0 = {x // 2 for x in T if x % 2 == 0}
    R0 = extend(P0, T0, cover)
    E = [2 * x for x in R0[len(P0):]]
    T1 = {(x - 1) // 2 for x in T if x % 2 != 0} | cover(E)
    R1 = extend(P1, T1, cover)
    O = [2 * x + 1 for x in R1[len(P1):]]
    return list(P) + O + E

def cover_two_sided(E):
    if not E: return set()
    h = max(abs(x) for x in E)
    return {x for x in range(-h - 1, h + 1)}           # odd values 2x+1 in [-2h-1, 2h+1]

def cover_ho(E):
    if not E: return set()
    h = max(E)
    return set(range(max(h, 0)))                         # Ho's rule verbatim

if __name__ == "__main__":
    which = sys.argv[1]; N = int(sys.argv[2])
    cover = cover_two_sided if which == 'two' else cover_ho
    P = []
    tg = [0] + [s * i for i in range(1, N) for s in (1, -1)]
    for t in tg:
        if t not in P:
            P = extend(P, {t}, cover)
            print('target', t, 'len', len(P), 'max', max(map(abs, P)), flush=True)
            if len(P) > 20000: break
    L = P[:20000]
    bad = mono4(L) if len(L) <= 3000 else None
    from lib import has_mono4
    w = has_mono4(L)
    print('first mono4:', w)
    if len(L) <= 3000:
        print('count', len(bad), 'examples', bad[:10])
