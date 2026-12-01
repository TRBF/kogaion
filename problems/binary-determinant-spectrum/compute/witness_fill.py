"""Find explicit 11x11 0-1 matrices realizing every conjectured value (0..738 and the
73 values above) by a random walk seeded with the high-determinant
witnesses in witnesses_ge739.json.  Floating point det is used only to guide the
walk; every recorded witness's determinant is recomputed exactly (Fraction-free
Bareiss on Python ints) before being stored.

usage: python witness_fill.py seedjson outjson maxsteps seed
"""
import sys, json, random
import numpy as np
from conj import CONJ


def exact_det(M):
    n = len(M)
    a = [list(map(int, r)) for r in M]
    prev, sign = 1, 1
    for k in range(n - 1):
        if a[k][k] == 0:
            sw = next((i for i in range(k + 1, n) if a[i][k] != 0), None)
            if sw is None:
                return 0
            a[k], a[sw] = a[sw], a[k]; sign = -sign
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                a[i][j] = (a[k][k] * a[i][j] - a[i][k] * a[k][j]) // prev
        prev = a[k][k]
    return sign * a[n - 1][n - 1]


def main():
    seedj, outj, maxsteps, seed = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
    rng = random.Random(seed)
    W = json.load(open(seedj))["witnesses"]
    pool = [np.array([[int(c) for c in row] for row in w["B"]]) for w in W.values()]
    found = {}
    for B in pool:
        found[abs(exact_det(B.tolist()))] = ["".join(map(str, r)) for r in B.tolist()]
    target = set(CONJ)  # all conjectured values 0..1458
    cur = pool[0].copy()
    steps = 0
    while steps < maxsteps and not target <= set(found):
        steps += 1
        if rng.random() < 0.01:
            cur = rng.choice(pool).copy()
        k = 1 if rng.random() < 0.7 else 2
        flips = [(rng.randrange(11), rng.randrange(11)) for _ in range(k)]
        for i, j in flips:
            cur[i, j] ^= 1
        d = int(round(abs(np.linalg.det(cur))))
        if d not in found:
            de = abs(exact_det(cur.tolist()))
            found[de] = ["".join(map(str, r)) for r in cur.tolist()]
            if de >= 300:
                pool.append(cur.copy())
        # keep walking in high region: undo if det dropped below a random floor
        if d < rng.choice((200, 400, 600)):
            for i, j in flips:
                cur[i, j] ^= 1
    missing = sorted(target - set(found))
    json.dump({"steps": steps, "missing_conjectured": missing,
               "witnesses": {str(k): {"B": found[k]} for k in sorted(found)}}, open(outj, "w"), indent=0)
    print("steps", steps, "found", len(found), "conjectured values missing:", len(missing), missing[:50])


if __name__ == "__main__":
    main()
