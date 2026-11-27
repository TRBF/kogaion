"""Latin-square quotient framework.
Q_N with N=2^m, coordinates indexed by V=F_2^m (ints 0..N-1).
pi(x) = (s(x), p(x)), s = XOR of indices a with x_a=1, p = parity.
Quotient = K_{N,N}: row u (p=0), column w (p=1), edge (u,w) <-> direction a=u^w.
A Latin square L (N x N, L[u][w] in range(N)) colours edge {x,x+e_a} by L[u][w]
where u = s(even endpoint), w = s(odd endpoint) = u^a.
Lift of colour set T connected iff quotient Gamma_T connected and the cycle
voltages (sum of e_a over cycle edges, as N-bit masks) span H, dim N-m-1.
"""
import itertools, random

def triple_ok(L, N, T):
    m = N.bit_length()-1
    # vertices: rows 0..N-1, cols N..2N-1
    adj = [[] for _ in range(2*N)]
    for u in range(N):
        for w in range(N):
            if L[u][w] in T:
                a = u ^ w
                adj[u].append((N+w, a)); adj[N+w].append((u, a))
    vol = [None]*(2*N); vol[0] = 0; st = [0]; order=[0]
    basis = {}
    nontree = []
    while st:
        v = st.pop()
        for (y, a) in adj[v]:
            if vol[y] is None:
                vol[y] = vol[v] ^ (1 << a); st.append(y)
    if any(x is None for x in vol): return False, 'disconn'
    r = 0
    for u in range(N):
        for (y, a) in adj[u]:
            c = vol[u] ^ vol[y] ^ (1 << a)
            while c:
                hb = c.bit_length()-1
                if hb in basis: c ^= basis[hb]
                else: basis[hb] = c; r += 1; break
    return r == N-m-1, r

def bad_triples(L, N, colours=None, stop=None):
    bad = []
    for T in itertools.combinations(range(N), 3):
        ok, info = triple_ok(L, N, set(T))
        if not ok:
            bad.append((T, info))
            if stop and len(bad) >= stop: break
    return bad

def is_latin(L, N):
    return all(sorted(r)==list(range(N)) for r in L) and all(sorted(L[u][w] for u in range(N))==list(range(N)) for w in range(N))

def random_latin(N, rng):
    # Jacobson-Matthews would be better; use random row-by-row with matchings
    import networkx as nx
    while True:
        L = []
        used_col = [set() for _ in range(N)]
        okk = True
        for u in range(N):
            G = nx.Graph()
            for w in range(N):
                for c in range(N):
                    if c not in used_col[w]:
                        G.add_edge(('w',w),('c',c), weight=rng.random())
            M = nx.max_weight_matching(G, maxcardinality=True)
            if len(M) < N: okk=False; break
            row=[None]*N
            for a,b in M:
                if a[0]=='c': a,b=b,a
                row[a[1]] = b[1]
            for w in range(N): used_col[w].add(row[w])
            L.append(row)
        if okk: return L

if __name__ == '__main__':
    import sys
    rng = random.Random(1)
    for N in [8,16]:
        for t in range(3):
            L = random_latin(N, rng); assert is_latin(L,N)
            b = bad_triples(L, N)
            print(N, 'random latin bad triples', len(b), b[:3])
        L = [[u^w for w in range(N)] for u in range(N)]
        print(N,'xor square bad', len(bad_triples(L,N)))
