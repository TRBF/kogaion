import itertools, random, sys, math
from latin_lift import triple_ok, is_latin

def deficit(L, N, T):
    m = N.bit_length()-1
    adj = [[] for _ in range(2*N)]
    for u in range(N):
        for w in range(N):
            if L[u][w] in T:
                a = u ^ w
                adj[u].append((N+w, a)); adj[N+w].append((u, a))
    vol = [None]*(2*N); vol[0] = 0; st = [0]
    while st:
        v = st.pop()
        for (y, a) in adj[v]:
            if vol[y] is None:
                vol[y] = vol[v] ^ (1 << a); st.append(y)
    nc = sum(1 for x in vol if x is None)
    if nc: return 100 + nc
    basis = {}; r = 0
    for u in range(N):
        for (y, a) in adj[u]:
            c = vol[u] ^ vol[y] ^ (1 << a)
            while c:
                hb = c.bit_length()-1
                if hb in basis: c ^= basis[hb]
                else: basis[hb] = c; r += 1; break
    return (N-m-1) - r

def score(L,N,triples):
    return sum(deficit(L,N,set(T)) for T in triples)

def row_cycle_switch(L, N, rng):
    r1, r2 = rng.sample(range(N), 2)
    # columns where... permutation: from column w, value L[r1][w]; find column w' where L[r2][w']==L[r1][w]
    pos2 = {L[r2][w]: w for w in range(N)}
    w0 = rng.randrange(N); w = w0; cyc = []
    while True:
        cyc.append(w); w = pos2[L[r1][w]]
        if w == w0: break
    for w in cyc: L[r1][w], L[r2][w] = L[r2][w], L[r1][w]
    return (r1, r2, cyc)

def undo(L, mv):
    r1, r2, cyc = mv
    for w in cyc: L[r1][w], L[r2][w] = L[r2][w], L[r1][w]

def search(N, seed, iters=20000, L=None):
    rng = random.Random(seed)
    if L is None:
        L = [[(u + w) % N for w in range(N)] for u in range(N)]
    triples = list(itertools.combinations(range(N), 3))
    s = score(L,N,triples); T=0.5
    for it in range(iters):
        mv = row_cycle_switch(L,N,rng)
        if len(mv[2]) == N and rng.random()<0.5: undo(L,mv); continue
        s2 = score(L,N,triples)
        if s2 <= s or rng.random() < math.exp(-(s2-s)/T): s = s2
        else: undo(L,mv)
        T = max(0.02, T*0.999)
        if s == 0: return L, it
    return None, s

if __name__=='__main__':
    N=int(sys.argv[1]); seed=int(sys.argv[2])
    L,info = search(N, seed, int(sys.argv[3]) if len(sys.argv)>3 else 20000)
    print(N, seed, info)
    if L: print(L); assert is_latin(L,N)
