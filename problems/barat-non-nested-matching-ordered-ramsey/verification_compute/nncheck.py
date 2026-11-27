# Independent verifier (written without reading the authors' code).
# Fact: a matching {(l_k,r_k)} sorted by l_1<...<l_n is non-nested iff r_1<...<r_n.
#  (=>) if l_a<l_b and r_a>r_b then l_a<l_b<r_b<r_a: nested.
#  (<=) if l_a<l_b, r_a<r_b: either l_a<r_a<l_b<r_b (separated) or l_a<l_b<r_a<r_b (crossing).
# Hence scanning vertices 1..m, each vertex is unused / opens a left / closes the OLDEST open left.
import itertools, random, sys

def max_nn(m, col, c, cap):
    """col[(i,j)] for i<j in 1..m, colour 0/1. Return min(cap, max size of NN matching in colour c)."""
    states = {0: 0}  # mask of open lefts -> best closed count
    best = 0
    for v in range(1, m + 1):
        new = {}
        rem = m - v  # vertices after v
        for mask, cnt in states.items():
            k = bin(mask).count('1')
            # skip v
            if k <= rem + 0:
                if new.get(mask, -1) < cnt: new[mask] = cnt
            # open v
            if cnt + k + 1 <= cap and k + 1 <= rem:
                nm = mask | (1 << v)
                if new.get(nm, -1) < cnt: new[nm] = cnt
            # close v with oldest open left
            if mask:
                low = mask & -mask
                l = low.bit_length() - 1
                if col[(l, v)] == c:
                    nm = mask ^ low
                    if new.get(nm, -1) < cnt + 1: new[nm] = cnt + 1
        states = new
    return states.get(0, 0)

def nested(e, f):
    (i, j), (s, t) = e, f
    return (i < s < t < j) or (s < i < j < t)

def brute_max(m, col, c):
    edges = [(i, j) for i in range(1, m+1) for j in range(i+1, m+1) if col[(i, j)] == c]
    best = 0
    def rec(start, used, chosen):
        nonlocal best
        best = max(best, len(chosen))
        for idx in range(start, len(edges)):
            e = edges[idx]
            if e[0] in used or e[1] in used: continue
            if any(nested(e, f) for f in chosen): continue
            chosen.append(e); rec(idx+1, used | {e[0], e[1]}, chosen); chosen.pop()
    rec(0, frozenset(), [])
    return best

if __name__ == '__main__' and sys.argv[1] == 'selftest':
    random.seed(12345)
    cnt = 0
    for trial in range(3000):
        m = random.randint(2, 9)
        p = random.random()
        col = {(i, j): (1 if random.random() < p else 0) for i in range(1, m+1) for j in range(i+1, m+1)}
        for c in (0, 1):
            a = max_nn(m, col, c, m // 2); b = brute_max(m, col, c)
            assert a == b, (m, col, c, a, b)
            cnt += 1
    print('selftest OK', cnt, 'comparisons')
