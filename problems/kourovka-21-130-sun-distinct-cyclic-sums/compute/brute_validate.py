"""Independent brute-force validation of ./sun (decision + cycle counts).
Group elements are tuples; for each subset A (|A|<=8) enumerate all (n-1)! orderings
with a_1 fixed and count those with pairwise distinct cyclic adjacent sums.
Includes even-order groups (ALLOW_EVEN) so the 'no arrangement' path is exercised."""
import itertools, random, subprocess, sys, os
from math import prod

def elems(mods):
    return list(itertools.product(*[range(m) for m in reversed(mods)]))  # last coord most significant? see enc

def enc(t, mods):
    # t is tuple in coordinate order (c0,c1,...) ; index = sum c_i * W_i, W_0=1
    x, w = 0, 1
    for c, m in zip(t, mods):
        x += c * w; w *= m
    return x

def brute(A, mods):
    A = list(A); n = len(A)
    add = lambda a, b: tuple((x + y) % m for x, y, m in zip(a, b, mods))
    cnt = 0
    for perm in itertools.permutations(A[1:]):
        cyc = (A[0],) + perm
        sums = {add(cyc[i], cyc[(i + 1) % n]) for i in range(n)}
        if len(sums) == n:
            cnt += 1
    return cnt // 2  # each undirected cycle counted twice (n>=3)

def run(mods, nsamp, rng, maxn=8):
    G = list(itertools.product(*[range(m) for m in mods]))
    N = len(G)
    subsets = []
    allsub = 2 ** N <= 5000
    if allsub:
        for r in range(3, min(N, maxn) + 1):
            subsets += list(itertools.combinations(G, r))
    else:
        for _ in range(nsamp):
            r = rng.randint(3, min(N, maxn))
            subsets.append(tuple(rng.sample(G, r)))
    masks = []
    for A in subsets:
        m = 0
        for t in A: m |= 1 << enc(t, mods)
        masks.append(m)
    env = dict(os.environ, ALLOW_EVEN="1")
    out = subprocess.run(["./sun", "one"] + [str(m) for m in mods], input="".join("%x\n" % m for m in masks),
                         capture_output=True, text=True, env=env).stdout.split("\n")
    bad = 0; nofail = 0
    for A, m, line in zip(subsets, masks, out):
        parts = dict(p.split("=") for p in line.split()[1:])
        c_dec, c_cnt = int(parts["dec"]), int(parts["cycles"])
        b = brute(sorted(A), mods)
        if (b > 0) != (c_dec == 1) or b != c_cnt:
            bad += 1; print("MISMATCH", mods, A, b, c_dec, c_cnt)
        if b == 0: nofail += 1
    print(f"group Z{'xZ'.join(map(str,mods))}: tested {len(subsets)} subsets ({'all' if allsub else 'random'} with 3<=|A|<={maxn}); "
          f"mismatches={bad}; subsets with NO arrangement={nofail}")
    return bad

rng = random.Random(1)
bad = 0
for mods in [(3,), (5,), (7,), (9,), (3, 3), (11,), (13,), (15,), (5, 5), (3, 9), (3, 3, 3), (21,), (35,),
             (4,), (6,), (8,), (2, 4), (2, 2, 2), (10,), (12,), (2, 6), (16,), (2, 2, 4)]:
    bad += run(mods, 400, rng)
print("TOTAL MISMATCHES", bad)
