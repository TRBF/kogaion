import itertools
from core import g6_decode, colourable, girth, cyc_edge_conn_ge4
from realize import realizations, comp_x

def props(n, edges):
    deg = [0] * n
    for u, v in edges: deg[u] += 1; deg[v] += 1
    return dict(n=n, cubic=all(d == 3 for d in deg), girth=girth(n, edges),
                c4=cyc_edge_conn_ge4(n, edges), class2=not colourable(n, edges))

def bdy(n, d):
    b = [0] * n
    for k, v in d.items(): b[k] = v
    return b

def kc_union(n, edges, x, y):
    U = set(); cnt = 0
    for c in (1, 2, 3):
        R = realizations(n, edges, bdy(n, {x: c, y: c}), 'Z22')
        cnt += len(R)
        for f in R:
            for d in (1, 2, 3):
                if d == c: continue
                U |= comp_x(n, edges, f, d, x)
    return U, cnt

def dist(n, edges, s):
    A = [[] for _ in range(n)]
    for u, v in edges: A[u].append(v); A[v].append(u)
    D = {s: 0}; q = [s]
    for a in q:
        for b in A[a]:
            if b not in D: D[b] = D[a] + 1; q.append(b)
    return D

def check_triple(n, edges, tri):
    res = []
    for perm in itertools.permutations((1, 2, 3)):
        res.append(bool(realizations(n, edges, bdy(n, dict(zip(tri, perm))), 'Z22', limit=1)))
    for two in range(3):
        for o in (1, 3):
            res.append(bool(realizations(n, edges, bdy(n, {x: (2 if i == two else o) for i, x in enumerate(tri)}), 'Z4', limit=1)))
    return res

A = "S????A?O@_D?BAD@BOF??OW?Ao?M?CA_?"
B = "[?_W@e?GG?G?_A??g?GCP?_O?KGG???G???A???Y??@???W?C?C???Bd????`??@"
C = "Y?HI@eOGG??B_??@g???T?a??@k?????CO?????gO?????L@??O???E_"

for name, g, x, y in (("A", A, 2, 15), ("B", B, 0, 2)):
    n, E = g6_decode(g)
    print(name, props(n, E))
    print(' G-x-y colourable', colourable(n, E, (x, y)))
    U, cnt = kc_union(n, E, x, y)
    miss = sorted(set(range(n)) - U)
    print(' #realizations', cnt, 'missing z', miss)
    for z in miss:
        dx = dist(n, E, z)
        print('  z', z, 'dist to {x,y}', min(dx[x], dx[y]), 'triple admissible flags', check_triple(n, E, (x, y, z)),
              'G-x-z col', colourable(n, E, (x, z)), 'G-y-z col', colourable(n, E, (y, z)))
    bic = all(colourable(n, E, p) for p in itertools.combinations(range(n), 2))
    print(' bicritical', bic)

n, E = g6_decode(C)
print("C", props(n, E))
bic = all(colourable(n, E, p) for p in itertools.combinations(range(n), 2))
print(' bicritical', bic)
R = realizations(n, E, bdy(n, {3: 1, 9: 1}), 'Z22')
sep = all(18 not in comp_x(n, E, f, 1, 10) for f in R)
print(' #real of 1(1_3+1_9)', len(R), 'all separate 10,18 in H_1:', sep)
R4 = realizations(n, E, bdy(n, {3: 1, 9: 1, 10: 1, 18: 1}), 'Z22')
print(' 1_{3,9,10,18} admissible:', len(R4) > 0, '#', len(R4))
# E2 equivalence: realizations of 1_{3,9,10,18} with 10,18 in same comp of H_1
print(' some real. of 1_S with 10~18 in H_1:', any(18 in comp_x(n, E, f, 1, 10) for f in R4))
# other splits
S = [3, 9, 10, 18]
for pair in itertools.combinations(S, 2):
    rest = [s for s in S if s not in pair]
    Rp = realizations(n, E, bdy(n, {pair[0]: 1, pair[1]: 1}), 'Z22')
    ok = any(rest[1] in comp_x(n, E, f, 1, rest[0]) for f in Rp)
    print('  split', pair, rest, 'works', ok, '#', len(Rp))
