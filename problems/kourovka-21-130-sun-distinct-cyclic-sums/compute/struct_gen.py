"""Generate structured subsets A of G = Z_m1 x ... (encoded as hex bitmasks, element index
x = sum c_i W_i, W_0 = 1, as in sun.c) and print them one per line (deduplicated), together
with their complements. Families:
  APs (all differences, all lengths), 2-dim progressions, unions of cosets of every cyclic
  subgroup (all unions if #cosets <= 16, else random), cosets/unions +- up to 2 elements,
  interval unions, symmetric sets B u -B, sumsets B+C of small random sets/APs,
  multiplicative-subgroup structures in Z_p (subgroups of Z_p^*, cosets, with/without 0),
  random subsets of a subgroup coset union, Sidon-free things like {x : 2x in S}."""
import itertools, random, sys
from math import gcd

mods = list(map(int, sys.argv[1:]))
W = [1]
for m in mods[:-1]: W.append(W[-1] * m)
N = 1
for m in mods: N *= m
rng = random.Random(2026 + N)

def coords(x): return tuple((x // w) % m for w, m in zip(W, mods))
def enc(c): return sum(ci * w for ci, w in zip(c, W))
def add(x, y): return enc(tuple((a + b) % m for a, b, m in zip(coords(x), coords(y), mods)))
def mul(k, x): return enc(tuple((k * a) % m for a, m in zip(coords(x), mods)))
ADD = [[add(x, y) for y in range(N)] for x in range(N)]
NEG = [mul(-1, x) for x in range(N)]
def order(x):
    k, y = 1, x
    while y != 0: y = ADD[y][x]; k += 1
    return k
out = set()
FULL = (1 << N) - 1
def emit(S):
    S = set(S)
    if 3 <= len(S): out.add(sum(1 << x for x in S))
    if 3 <= N - len(S): out.add(FULL & ~sum(1 << x for x in S))
def mk(lst): return set(lst)
def translate(S, g): return {ADD[s][g] for s in S}

# cyclic subgroups
subgroups = {}
for x in range(N):
    H = {0}; y = x
    while y != 0: H.add(y); y = ADD[y][x]
    subgroups[frozenset(H)] = x
# also products of two cyclic subgroups (gives all subgroups for rank <= 2)
H2 = set()
for H in list(subgroups):
    for K in list(subgroups):
        S = frozenset(ADD[h][k] for h in H for k in K)
        H2.add(S)
allsub = set(subgroups) | H2
# APs
for d in range(1, N):
    o = order(d)
    seq = [0]
    for i in range(1, N): seq.append(ADD[seq[-1]][d])
    for k in range(3, N + 1):
        if k <= o: emit(seq[:k])
        # AP plus / minus elements
        if k <= o and k + 1 <= N:
            for _ in range(3):
                e = rng.randrange(N); emit(set(seq[:k]) | {e})
                emit(set(seq[:k]) - {seq[rng.randrange(k)]})
    # union of two APs with same difference
    for k1 in range(1, min(o, 12) + 1):
        for k2 in range(1, min(o, 12) + 1):
            g = rng.randrange(N); emit(set(seq[:k1]) | translate(set(seq[:k2]), g))
# 2-dim progressions
for d1 in range(1, N):
    for d2 in range(d1 + 1, N):
        if rng.random() > 0.15: continue
        for a in range(2, 8):
            for b in range(2, 8):
                S = set()
                for i in range(a):
                    for j in range(b):
                        S.add(enc(tuple((i * c1 + j * c2) % m for c1, c2, m in zip(coords(d1), coords(d2), mods))))
                emit(S)
# unions of cosets of subgroups
for H in allsub:
    H = set(H)
    if len(H) in (1, N): continue
    cosets = []; seen = set()
    for g in range(N):
        if g in seen: continue
        C = translate(H, g); cosets.append(C); seen |= C
    r = len(cosets)
    if r <= 16:
        choices = itertools.chain.from_iterable(itertools.combinations(range(r), t) for t in range(1, r + 1))
    else:
        choices = (rng.sample(range(r), rng.randint(1, r)) for _ in range(20000))
    for ch in choices:
        S = set().union(*[cosets[i] for i in ch])
        emit(S)
        for _ in range(2):
            T = set(S)
            for _ in range(rng.randint(1, 2)):
                e = rng.randrange(N)
                T ^= {e}
            emit(T)
    # random subset of a union of cosets / random subset of H
    for _ in range(300):
        ch = rng.sample(range(r), rng.randint(1, r))
        U = list(set().union(*[cosets[i] for i in ch]))
        if len(U) >= 3: emit(rng.sample(U, rng.randint(3, len(U))))
# interval unions (cyclic structure along each generator)
for a in range(1, N):
    for b in range(N):
        for c in range(1, 8):
            if rng.random() < 0.3:
                emit(set(range(a)) | {(b + i) % N for i in range(c)} if len(mods) == 1 else set(range(a)) | translate(set(range(c)), b))
# symmetric sets and B u -B
for _ in range(20000):
    B = rng.sample(range(N), rng.randint(1, N // 2 + 1))
    emit(set(B) | {NEG[b] for b in B})
    emit((set(B) | {NEG[b] for b in B}) | {0})
    emit((set(B) | {NEG[b] for b in B}) - {0})
# sumsets
for _ in range(20000):
    B = rng.sample(range(N), rng.randint(2, 4)); C = rng.sample(range(N), rng.randint(2, 5))
    emit({ADD[b][c] for b in B for c in C})
# Z_p multiplicative structures
if len(mods) == 1:
    p = N
    units = [u for u in range(1, p) if gcd(u, p) == 1]
    for u in units:
        M = {1}; y = u
        while y != 1: M.add(y); y = y * u % p
        for c in units[:]:
            S = {c * m % p for m in M}
            emit(S); emit(S | {0})
            emit(S | {0, (c * 0 + 1) % p})
    # {x : 2x in interval}, i.e. halved intervals
    inv2 = (p + 1) // 2
    for k in range(3, p):
        emit({(i * inv2) % p for i in range(k)})
        emit({(i * i) % p for i in range(k)})          # squares 0..k-1
        emit({(i * i * i) % p for i in range(k)})
for m in sorted(out): print("%x" % m)
print(f"# {len(out)} structured sets for {mods}", file=sys.stderr)
