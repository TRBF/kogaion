# validate find_nn_matching against brute force over all matchings on small m
import itertools, random, sys
from nn import *
def brute(m, n, col, c):
    E = [e for e, x in col.items() if x == c]
    for S in itertools.combinations(E, n):
        if is_nonnested_matching(S):
            return True
    return False
random.seed(1)
cnt = 0
for trial in range(3000):
    m = random.randint(4, 9); n = random.randint(2, 4)
    p = random.random()
    col = {(i, j): int(random.random() < p) for i in range(1, m+1) for j in range(i+1, m+1)}
    adj = colour_classes(m, col)
    for c in (0, 1):
        r = find_nn_matching(m, n, adj[c])
        b = brute(m, n, col, c)
        assert (r is not None) == b, (m, n, col, c)
        if r is not None:
            assert len(r) == n and is_nonnested_matching(r) and all(col[e] == c for e in r)
        cnt += 1
print("ok", cnt)
