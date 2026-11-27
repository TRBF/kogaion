"""Independent checker (different code path: DFS over Hamiltonian cycles with explicit B-vertex usage, no matching code).
Input JSON: {"n":n, "B":[...]} where B entries are either lists of A-vertices or {"set":[...],"mult":k}.
Prints dHp status (with the violating S if any) and whether a rainbow Ham cycle (= cycle of length 2n in G) exists."""
import sys, json, itertools
d = json.load(open(sys.argv[1])); n = d['n']
B = []
for e in d['B']:
    if isinstance(e, dict): B += [frozenset(e['set'])] * e['mult']
    else: B.append(frozenset(e))
ok = True
for k in range(2, n + 1):
    for S in itertools.combinations(range(n), k):
        c = sum(1 for b in B if len(b & set(S)) >= 2)
        if c < k: print('dHp FAILS at', S, c); ok = False
print('dHp holds' if ok else 'dHp violated', '|B|=', len(B))
# cycle a_0 b a_1 b ... in bipartite graph G: DFS over A-order and B-choices
def dfs(path, usedA, usedB):
    u = path[-1]
    if len(path) == n:
        for i, b in enumerate(B):
            if i not in usedB and u in b and 0 in b: return path
        return None
    for v in range(1, n):
        if v in usedA: continue
        seen = set()
        for i, b in enumerate(B):
            if i in usedB or u not in b or v not in b or b in seen: continue
            seen.add(b)   # identical copies interchangeable
            r = dfs(path + [v], usedA | {v}, usedB | {i})
            if r: return r
    return None
r = dfs([0], {0}, frozenset())
print('covering cycle exists:', r is not None, r)
