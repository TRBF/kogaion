"""Ho's construction (arXiv:2609.12780) for N0, reproduced to validate tooling."""
import sys, functools
from lib import tri, unsafe, has_mono4
sys.setrecursionlimit(10000)
cmp = lambda a,b: -1 if tri(a,b) else 1
def rev_tri(S): return sorted(S, key=functools.cmp_to_key(cmp), reverse=True)

def extend(P, T):
    m = max(P) if P else 0
    if m == 0:
        S = set(P) | set(T)
        Q = rev_tri(S)
        assert Q[:len(P)] == list(P)
        return Q
    P0 = [x // 2 for x in P if x % 2 == 0]
    P1 = [(x - 1) // 2 for x in P if x % 2 == 1]
    T0 = {x // 2 for x in T if x % 2 == 0}
    R0 = extend(P0, T0)
    E = [2 * x for x in R0[len(P0):]]
    h = max(E) if E else 0
    T1 = {(x - 1) // 2 for x in T if x % 2 == 1} | set(range(h))
    R1 = extend(P1, T1)
    O = [2 * x + 1 for x in R1[len(P1):]]
    return list(P) + O + E

if __name__ == "__main__":
    P = []
    for n in range(int(sys.argv[1]) if len(sys.argv) > 1 else 6):
        if n not in P: P = extend(P, {n})
    print(len(P), P[:15])
    print("unsafe:", unsafe(P[:3000]) if len(P) < 3000 else "skip", "mono4 in prefix 3000:", has_mono4(P[:3000]))
