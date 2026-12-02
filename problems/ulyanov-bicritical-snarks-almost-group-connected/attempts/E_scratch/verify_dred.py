"""Literal check of Lemma E4 (d-reduction): b, d, x in T_d(b), D = D_d(b),
b0 = b + d(|D| 1_x + 1_D) (two-valued on T_d(b)).  For a realization f0 of b0 with D in comp_x(H_d(f0)),
build a join J in a spanning tree of comp_x with odd(J) = D (+x if |D| odd), set f = f0 + d 1_J,
and assert: f nowhere-zero, df = b, H_d(f) = H_d(f0).  Also records how often some f0 works (for that d,x).
Usage: verify_dred.py file.g6 index nsamples seed maxsupp"""
import sys, random
import networkx as nx
from ekc import setup, realizations
path, gi, ns, seed, maxs = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
lines=[l.strip() for l in open(path,'rb') if l.strip()]
G=nx.convert_node_labels_to_integers(nx.from_graph6_bytes(lines[gi]))
S=setup(G); n,adj,E,eidx,inc=S[0],S[1],S[2],S[3],S[4]
def eid(a,u): return eidx[(min(a,u),max(a,u))]
rnd=random.Random(seed); checked=ok=nocov=0
for _ in range(ns):
    k=rnd.randint(3,maxs); Sp=rnd.sample(range(n),k)
    while True:
        vals=[rnd.randint(1,3) for _ in range(k-1)]; last=0
        for v in vals: last^=v
        if last: break
    b=[0]*n
    for v,c in zip(Sp,vals+[last]): b[v]=c
    for d in (1,2,3):
        T=[v for v in Sp if b[v]!=d]; D=[v for v in Sp if b[v]==d]
        if not T: continue
        x=rnd.choice(T)
        b0=b[:]; 
        for v in D: b0[v]=0
        if len(D)%2: b0[x]^=d
        R=realizations(S,b0,5000)
        found=False
        for f0 in R:
            # BFS tree of comp_x in H_d(f0)
            par={x:None}; order=[x]
            for a in order:
                for u in adj[a]:
                    if u not in par and f0[eid(a,u)]!=d: par[u]=a; order.append(u)
            if not all(v in par for v in D): continue
            found=True
            U=set(D)
            if len(D)%2: U^={x}
            # leaf-peeling join on the tree
            J=set(); need={v:(v in U) for v in order}
            for v in reversed(order[1:]):
                if need[v]: J.add(eid(v,par[v])); need[v]=False; need[par[v]]= not need[par[v]]
            assert not need[x]
            f=f0[:]
            for e in J: f[e]^=d
            assert all(f), 'zero value'
            for v in range(n):
                s=0
                for j in inc[v]: s^=f[j]
                assert s==b[v], 'boundary'
            assert [c!=d for c in f]==[c!=d for c in f0], 'H_d changed'
            checked+=1; break
        if found: ok+=1
        else: nocov+=1
print('graph',gi,'n',n,'constructions checked',checked,'(b,d,x) with a covering f0:',ok,'without (in first 5000 realizations):',nocov)
