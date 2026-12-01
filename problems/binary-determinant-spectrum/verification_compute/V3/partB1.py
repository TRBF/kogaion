"""V3: parse nonconj candidates, recheck exactly, canonicalise under signed permutations
via nauty (dreadnaut) on a doubled colored graph; canonical form is self-certifying
(each G is explicitly mapped by a signed permutation to its canonical matrix C)."""
import sys, re, json, hashlib, subprocess
from fractions import Fraction
sys.path.insert(0, '.')
ROOT = sys.argv[1]
FN = ROOT + "/compute/out/t12_739.nonconj.txt"
n = 12
raw = open(FN, 'rb').read()
print("sha256", hashlib.sha256(raw).hexdigest())
# conj list from partA parsing
txt = open(ROOT + "/lit_check.md").read()
line = re.search(r"Conjectured spectrum for 0-1 order 11.*?:\n(.*?)\n", txt, re.S).group(1)
conj = set()
for tok in re.findall(r"\[\d+,\d+\]|\d+", line):
    if tok.startswith('['):
        a, b = map(int, tok[1:-1].split(',')); conj |= set(range(a, b+1))
    else: conj.add(int(tok))

def det_and_minors(G):
    a = [[Fraction(x) for x in r] for r in G]; minors = []; d = Fraction(1)
    for k in range(n):
        piv = a[k][k]
        if piv <= 0: return None, minors
        d *= piv; minors.append(d)
        for i in range(k+1, n):
            f = a[i][k] / piv
            for j in range(k, n): a[i][j] -= f * a[k][j]
    return d, minors

def parity_ok(G):
    cls = [None]*n; cls[0] = 0
    for j in range(1, n): cls[j] = 0 if G[0][j] % 4 == 0 else 1
    for i in range(n):
        for j in range(n):
            if i == j: continue
            if G[i][j] % 2: return False
            want = 0 if cls[i] == cls[j] else 2
            if G[i][j] % 4 != want: return False
            if abs(G[i][j]) > 10: return False
    return True

def canon(G):
    # vertices 0..23 : 2i = i+, 2i+1 = i-; intermediate vertex per unordered base pair, colored
    pairs = []
    for u in range(24):
        for w in range(u+1, 24):
            i, si = divmod(u, 2); j, sj = divmod(w, 2)
            if i == j: c = -12
            else: c = G[i][j] * (1 if si == sj else -1)
            pairs.append((c, u, w))
    pairs.sort()
    N = 24 + len(pairs)
    adj = {k: [] for k in range(N)}
    cells = [[0, 23]]; prev = None
    for idx, (c, u, w) in enumerate(pairs):
        x = 24 + idx; adj[u].append(x); adj[w].append(x)
        if c != prev: cells.append([x, x]); prev = c
        else: cells[-1][1] = x
    cellsizes = tuple((pairs[c0-24][0], c1-c0+1) for c0, c1 in cells[1:])
    s = ["n=%d g" % N]
    for k in range(N):
        s.append(" ".join(map(str, adj[k])) + ";")
    s[-1] = s[-1][:-1] + "."
    f = "f=[" + "|".join("%d:%d" % (a, b) for a, b in cells) + "]"
    cmd = "-a -m\n" + "\n".join(s) + "\n" + f + " c x b\n"
    out = subprocess.run(["./dreadnaut"], input=cmd, capture_output=True, text=True).stdout
    nums = []
    for ln in out.splitlines():
        if re.match(r"\s*\d+\s*:", ln): break
        if re.fullmatch(r"[\d\s]+", ln) and ln.strip(): nums += list(map(int, ln.split()))
    lab = nums[-N:]
    assert sorted(lab) == list(range(N)), out[:500]
    base = lab[:24]
    assert sorted(base) == list(range(24))
    order = []; seen = set()
    for u in base:
        i, si = divmod(u, 2)
        if i not in seen: seen.add(i); order.append((i, 1 if si == 0 else -1))
    C = tuple(tuple(sa*sb*G[ia][ib] for (ib, sb) in order) for (ia, sa) in order)
    return C, cellsizes

recs = []
bad = 0
for ln in raw.decode().splitlines():
    p = list(map(int, ln.split()))
    assert len(p) == 67
    v = p[0]; G = [[12 if i == j else 0 for j in range(n)] for i in range(n)]
    k = 1
    for j in range(1, n):
        for i in range(j):
            G[i][j] = G[j][i] = p[k]; k += 1
    ok = all(G[i][j] == G[j][i] for i in range(n) for j in range(n)) and all(G[i][i] == 12 for i in range(n))
    ok &= parity_ok(G)
    d, minors = det_and_minors(G)
    ok &= d is not None and d == (v * 2**11)**2
    ok &= v not in conj and 739 <= v <= 1457
    if not ok: bad += 1; print("BAD", ln[:80])
    recs.append((v, G))
print("records", len(recs), "bad", bad)
from collections import Counter, defaultdict
perv = Counter(v for v, _ in recs)
print("per-v candidates", dict(sorted(perv.items())))
classes = defaultdict(list)
for idx, (v, G) in enumerate(recs):
    C, cs = canon(G)
    # self-certification: C is a signed permutation image of G with the same det
    classes[C].append(idx)
    if idx % 1000 == 0: print("canon", idx, len(classes), flush=True)
print("distinct classes", len(classes))
percl = Counter(recs[ix[0]][0] for ix in classes.values())
print("per-v classes", dict(sorted(percl.items())))
with open("reps.jsonl", "w") as f:
    for cid, (C, ix) in enumerate(sorted(classes.items(), key=lambda t: t[1][0])):
        v = recs[ix[0]][0]
        f.write(json.dumps({"cid": cid, "v": v, "members": ix, "G": [list(r) for r in C]}) + "\n")
