"""Positive control: random +-1 matrices with large |det|, Gram under random signed permutation."""
import random, sys
from fractions import Fraction
n, N, seed = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
random.seed(seed)
def det(M):
    M = [r[:] for r in M]; m = len(M); prev = 1; sign = 1
    for k in range(m - 1):
        if M[k][k] == 0:
            p = next((i for i in range(k + 1, m) if M[i][k]), None)
            if p is None: return 0
            M[k], M[p] = M[p], M[k]; sign = -sign
        for i in range(k + 1, m):
            for j in range(k + 1, m):
                M[i][j] = (M[k][k] * M[i][j] - M[i][k] * M[k][j]) // prev
        prev = M[k][k]
    return sign * M[m - 1][m - 1]
out = 0
while out < N:
    R = [[random.choice((1, -1)) for _ in range(n)] for _ in range(n)]
    # hill-climb a bit to get large determinants
    d = abs(det(R))
    for _ in range(200):
        i, j = random.randrange(n), random.randrange(n)
        R[i][j] = -R[i][j]
        d2 = abs(det(R))
        if d2 >= d: d = d2
        else: R[i][j] = -R[i][j]
    if d == 0: continue
    perm = list(range(n)); random.shuffle(perm)
    sg = [random.choice((1, -1)) for _ in range(n)]
    Rp = [[sg[i] * x for x in R[perm[i]]] for i in range(n)]
    G = [[sum(a * b for a, b in zip(Rp[i], Rp[j])) for j in range(n)] for i in range(n)]
    v = d >> (n - 1)
    print(v, 0, '|', ' '.join(str(G[i][j]) for i in range(n) for j in range(i + 1, n)))
    out += 1
