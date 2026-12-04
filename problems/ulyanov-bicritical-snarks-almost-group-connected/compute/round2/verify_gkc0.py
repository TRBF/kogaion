"""Independent check of GKC0 failures (Python, generic realization enumeration in BFS edge order).
GKC0(b'=c1_{S'}, x, w): some realization f' of b' has x,w in one component of {e: f'(e) != c}.
For each failure line (graph6, S', x, missing w) verify the failure, then for the 4-set S = S' + {x,w}
test the weak (existential) version: for which of the 3 pair-splits S = P + Q does some realization of c1_P
connect the two vertices of Q in H_c?  Usage: verify_gkc0.py gkc_output_file"""
import sys, re, json
sys.path.insert(0, '.')
from verify_kc_cex import parse_g6, comp
def realizations_bfs(n, E, b):
    adj = [[] for _ in range(n)]
    for i, (u, v) in enumerate(E): adj[u].append((v, i)); adj[v].append((u, i))
    order = []; seen = set(); vis = {0}; q = [0]
    while q:
        a = q.pop(0)
        for u, i in adj[a]:
            if i not in seen: seen.add(i); order.append(i)
            if u not in vis: vis.add(u); q.append(u)
    last = {}
    for p, i in enumerate(order):
        for v in E[i]: last[v] = p
    closing = [[] for _ in order]
    for v, p in last.items(): closing[p].append(v)
    inc = [[i for _, i in adj[v]] for v in range(n)]
    f = [0] * len(E)
    def rec(p):
        if p == len(order): yield list(f); return
        i = order[p]
        for c in (1, 2, 3):
            f[i] = c
            if all((f[inc[v][0]] ^ f[inc[v][1]] ^ f[inc[v][2]]) == b[v] for v in closing[p]):
                yield from rec(p + 1)
        f[i] = 0
    yield from rec(0)
def connects(n, E, P, Q, c=1):
    b = [0] * n
    for v in P: b[v] = c
    R = list(realizations_bfs(n, E, b))
    x, w = Q
    return any(w in comp(n, E, f, x, c) for f in R), len(R)
seen = set(); res = []
for l in open(sys.argv[1]):
    m = re.match(r"GKC0_FAIL g=\d+ (\S+) S'=\{([\d,]+)\} c=(\d) x=(\d+) missing_w=([\d,]+)", l)
    if not m: continue
    s = m.group(1); Sp = [int(t) for t in m.group(2).split(',') if t]; x = int(m.group(4))
    n, E = parse_g6(s)
    for w in [int(t) for t in m.group(5).split(',') if t]:
        S = tuple(sorted(Sp + [x, w]))
        if (s, S) in seen: continue
        seen.add((s, S))
        ok, nr = connects(n, E, Sp, (x, w))
        splits = {}
        for a in S[1:]:
            Q = (S[0], a); P = [v for v in S if v not in Q]
            splits[str((P, Q))] = connects(n, E, P, Q)[0]
        res.append({'graph6': s, 'S': S, 'failing_split': [Sp, [x, w]], 'confirmed_fail': not ok, 'nreal': nr, 'splits_ok': splits, 'weak_GKC0_holds': any(splits.values())})
        print(json.dumps(res[-1]), flush=True)
