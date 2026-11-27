"""Exact checkers for monotone 4-APs in a finite list of distinct integers.

A monotone 4-AP in a list f(0..N-1) is i<j<k<l with f(i),f(j),f(k),f(l) an
arithmetic progression with nonzero difference (either sign), in that order.

Two independent code paths:
  find_4aps(seq)        O(N^2): for each pair of positions i<j, the next terms are forced.
  find_4aps_brute(seq)  O(|S| * span): enumerate (a, d) over values, check positions.
"""


def find_4aps(seq, k=4, limit=None):
    pos = {v: i for i, v in enumerate(seq)}
    assert len(pos) == len(seq), "entries must be distinct"
    out = []
    n = len(seq)
    for i in range(n):
        a = seq[i]
        for j in range(i + 1, n):
            d = seq[j] - a
            p = j
            ok = True
            for t in range(2, k):
                q = pos.get(a + t * d)
                if q is None or q < p:
                    ok = False
                    break
                p = q
            if ok:
                out.append(tuple(a + t * d for t in range(k)))
                if limit and len(out) >= limit:
                    return out
    return out


def find_4aps_brute(seq, k=4):
    pos = {v: i for i, v in enumerate(seq)}
    vals = sorted(pos)
    lo, hi = vals[0], vals[-1]
    span = hi - lo
    out = set()
    for a in vals:
        for d in range(1, span // (k - 1) + 1):
            terms = [a + t * d for t in range(k)]
            if all(x in pos for x in terms):
                ps = [pos[x] for x in terms]
                if all(ps[t] < ps[t + 1] for t in range(k - 1)):
                    out.add(tuple(terms))
                elif all(ps[t] > ps[t + 1] for t in range(k - 1)):
                    out.add(tuple(reversed(terms)))
    return sorted(out)


def has_k_ap(seq, k):
    return bool(find_4aps(seq, k=k, limit=1))


def binary_order_key(x, bits=64):
    """2-adic order: x before y iff the bit of x at position v2(y-x) is 0.
    Works for negative x via two's complement (Python >> is arithmetic)."""
    k = 0
    for i in range(bits):
        k = (k << 1) | ((x >> i) & 1)
    return k


def binary_order(S):
    return sorted(S, key=binary_order_key)


if __name__ == "__main__":
    import random, sys
    random.seed(1)
    # cross-check the two checkers on random lists
    for trial in range(300):
        n = random.randint(4, 40)
        S = random.sample(range(-30, 31), n)
        a = sorted(find_4aps(S)); b = find_4aps_brute(S)
        assert a == b, (S, a, b)
        a3 = sorted(find_4aps(S, 3)); b3 = find_4aps_brute(S, 3)
        assert a3 == b3
    print("checkers agree on 300 random lists")
