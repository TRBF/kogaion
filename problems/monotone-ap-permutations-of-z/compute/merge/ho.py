"""Ho's 4AP-free list of N_0 (arXiv:2609.12780, Algorithm 1), re-implemented from the
algorithm statement (as summarised in the docstring of Roma-Shem/erdos-195-partial-results
experiments/ho.py; their code was read but not executed here):
  x <| y iff at the lowest differing bit, x has 1 and y has 0.
  Extend(P,T): m=max P; if m==0 return P u T sorted in reverse <|-order (P is [] or [0]).
     E = 2*(Extend(P0, T0) minus prefix P0)      (P0 = evens/2, T0 = even targets/2)
     O = 2*(Extend(P1, T1 u [0,h)) minus prefix P1)+1, h = max E (0 if E empty)
     return P + O + E
  List: P_{n+1} = Extend(P_n, {n}) whenever n not yet present.
"""
import sys
sys.setrecursionlimit(100000)


def _key(x):
    # <| : compare bits from LSB; 1 before 0.  Ascending key == <|-order.
    k = 0
    for i in range(64):
        k = (k << 1) | (1 - ((x >> i) & 1))
    return k


def extend(P, T):
    m = max(P) if P else 0
    if m == 0:
        return sorted(set(P) | set(T), key=_key, reverse=True)
    P0 = [x // 2 for x in P if x % 2 == 0]
    P1 = [x // 2 for x in P if x % 2 == 1]
    R0 = extend(P0, {t // 2 for t in T if t % 2 == 0})
    E = [2 * x for x in R0[len(P0):]]
    h = max(E) if E else 0
    R1 = extend(P1, {t // 2 for t in T if t % 2 == 1} | set(range(h)))
    O = [2 * x + 1 for x in R1[len(P1):]]
    return P + O + E


def ho_list(min_len=None, cover=None):
    """Prefix of Ho's list containing [0,cover) (or of length >= min_len)."""
    P = []
    present = set()
    n = 0
    while True:
        if cover is not None and all(i in present for i in range(cover)):
            return P
        if min_len is not None and len(P) >= min_len:
            return P
        if n not in present:
            newP = extend(P, {n})
            assert newP[:len(P)] == P
            P = newP
            present = set(P)
        n += 1


if __name__ == "__main__":
    sys.path.insert(0, __file__.rsplit('/', 2)[0] + '/tools')
    from ap4 import find_4aps
    L = ho_list(cover=int(sys.argv[1]) if len(sys.argv) > 1 else 200)
    print("len", len(L), "max", max(L))
    print("first 40:", L[:40])
    print("monotone 4-APs in prefix:", len(find_4aps(L)))
