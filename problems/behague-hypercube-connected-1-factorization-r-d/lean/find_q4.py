"""Find a 1-factorization of Q_4 whose every 3-union is connected (random backtracking)."""
import random, itertools, sys
d = 4; N = 1 << d
edges = [(u, u ^ (1 << i)) for u in range(N) for i in range(d) if u < u ^ (1 << i)]
def connected(col, S):
    adj = {u: [] for u in range(N)}
    for (u, v), c in col.items():
        if c in S: adj[u].append(v); adj[v].append(u)
    seen = {0}; st = [0]
    while st:
        u = st.pop()
        for w in adj[u]:
            if w not in seen: seen.add(w); st.append(w)
    return len(seen) == N
def search(rng):
    col = {}
    used = {u: set() for u in range(N)}
    order = edges[:]; rng.shuffle(order)
    def bt(k):
        if k == len(order): return True
        u, v = order[k]
        cs = list(range(d)); rng.shuffle(cs)
        for c in cs:
            if c not in used[u] and c not in used[v]:
                col[(u, v)] = c; used[u].add(c); used[v].add(c)
                if bt(k + 1): return True
                del col[(u, v)]; used[u].discard(c); used[v].discard(c)
        return False
    return col if bt(0) else None
rng = random.Random(1)
for t in range(100000):
    col = search(rng)
    if col and all(connected(col, set(S)) for S in itertools.combinations(range(d), 3)):
        print(sorted(((u, v), c) for (u, v), c in col.items()))
        break
