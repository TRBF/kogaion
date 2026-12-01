"""Positive control for ./decomp: random +-1 matrices R (order n), G = Q R R^T Q^T for a
random signed permutation Q; ./decomp must report DECOMP for every one.
usage: python decomp_posctl.py n count seed"""
import sys, random, subprocess, tempfile, os
n, cnt, seed = map(int, sys.argv[1:4]); rng = random.Random(seed)
lines = []
for _ in range(cnt):
    R = [[rng.choice((-1, 1)) for _ in range(n)] for _ in range(n)]
    # bias some instances toward near-orthogonal rows (high det) by greedy row choice
    if rng.random() < 0.5:
        for i in range(1, n):
            best = None
            for _t in range(200):
                r = [rng.choice((-1, 1)) for _ in range(n)]
                sc = sum(abs(sum(a * b for a, b in zip(r, R[j]))) for j in range(i))
                if best is None or sc < best[0]:
                    best = (sc, r)
            R[i] = best[1]
    G = [[sum(a * b for a, b in zip(R[i], R[j])) for j in range(n)] for i in range(n)]
    perm = list(range(n)); rng.shuffle(perm); sg = [rng.choice((-1, 1)) for _ in range(n)]
    H = [[sg[i] * sg[j] * G[perm[i]][perm[j]] for j in range(n)] for i in range(n)]
    lines.append("0 " + " ".join(str(H[i][j]) for j in range(1, n) for i in range(j)) + "\n")
with tempfile.TemporaryDirectory() as td:
    fi, fo = os.path.join(td, "i"), os.path.join(td, "o")
    open(fi, "w").writelines(lines)
    subprocess.run([os.path.join(os.path.dirname(os.path.abspath(__file__)), "decomp"), str(n), fi, fo], check=True)
    res = [l.split()[2] for l in open(fo)]
print({r: res.count(r) for r in set(res)})
