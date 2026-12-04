"""Critic: test a Generalized Kempe Cover (GKC) induction hypothesis, Z2^2 encoded as {1,2,3} with xor.
GKC(b',x,d): for admissible b', x in supp b', d not in {0,b'(x)}:
   union over realizations f' of b' of comp_x(H_d(f')) contains every w not in supp b'.
If GKC holds for all (b',x,d), then every target b with some x,w in supp b, b(x)!=b(w), is admissible
from b' = b + b(w)(1_x+1_w) (support one smaller): induction on support size.
Usage: gkc_test.py file.g6 index maxsupp nsamples seed"""
import sys, itertools, random
import networkx as nx

def realizations(G, adj, E, eidx, b, limit):
    n = len(adj)
    order = list(range(len(E)))
    # order edges by BFS for pruning
    seen=set(); order=[]
    for e in nx.edge_bfs(G, 0):
        i = eidx[tuple(sorted(e[:2]))]
        if i not in seen: seen.add(i); order.append(i)
    inc = [[eidx[tuple(sorted((v,u)))] for u in adj[v]] for v in range(n)]
    last = {}  # vertex -> position where its last edge is assigned
    for p,i in enumerate(order):
        for v in E[i]: last[v]=p
    closing = [[] for _ in order]
    for v,p in last.items(): closing[p].append(v)
    f = [0]*len(E); out=[]
    def rec(p):
        if len(out) >= limit: return
        if p == len(order): out.append(f[:]); return
        i = order[p]
        for c in (1,2,3):
            f[i]=c
            ok=True
            for v in closing[p]:
                s=0
                for j in inc[v]: s ^= f[j]
                if s != b[v]: ok=False; break
            if ok: rec(p+1)
        f[i]=0
    rec(0)
    return out

def comp(adj, E, eidx, f, x, d):
    s={x}; st=[x]
    while st:
        a=st.pop()
        for u in adj[a]:
            if u not in s and f[eidx[(min(a,u),max(a,u))]] != d:
                s.add(u); st.append(u)
    return s

def main():
    path, gi, maxsupp, ns, seed = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
    lines=[l.strip() for l in open(path,'rb') if l.strip()]
    G=nx.convert_node_labels_to_integers(nx.from_graph6_bytes(lines[gi]))
    n=G.number_of_nodes(); adj=[list(G[v]) for v in range(n)]
    E=[tuple(sorted(e)) for e in G.edges()]; eidx={e:i for i,e in enumerate(E)}
    rnd=random.Random(seed)
    fails=0; tested=0; inadm=0
    for _ in range(ns):
        k=rnd.randint(2,maxsupp)
        S=rnd.sample(range(n),k)
        while True:
            vals=[rnd.randint(1,3) for _ in range(k-1)]
            last=0
            for v in vals: last^=v
            if last: break
        b=[0]*n
        for v,c in zip(S,vals+[last]): b[v]=c
        R=realizations(G,adj,E,eidx,b,limit=4000)
        if not R: inadm+=1; continue
        for x in S:
            for d in (1,2,3):
                if d==b[x]: continue
                cov=set()
                for f in R:
                    cov|=comp(adj,E,eidx,f,x,d)
                    if len(cov)==n: break
                miss=[w for w in range(n) if b[w]==0 and w not in cov]
                tested+=1
                if miss:
                    fails+=1
                    if fails<=5: print('GKC FAIL', 'b=',{v:b[v] for v in S}, 'x=',x,'d=',d,'missing w',miss,'#real',len(R), flush=True)
    print('graph',gi,'n',n,'tested (b,x,d):',tested,'fails:',fails,'non-admissible b sampled:',inadm, flush=True)

main()
