"""For GKC failures (b',x,d,w), check whether the target b=b'+d(1_x+1_w) is admissible at all.
If not, the failure is forced (GKC(b',x,d,w) implies admissibility of b).
Usage: gkc_fail_nature.py file.g6 index nsamples seed maxsupp"""
import sys, random
import networkx as nx
from ekc import setup, realizations
path, gi, ns, seed, maxs = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
lines=[l.strip() for l in open(path,'rb') if l.strip()]
G=nx.convert_node_labels_to_integers(nx.from_graph6_bytes(lines[gi]))
S=setup(G); n,adj,E,eidx=S[0],S[1],S[2],S[3]
def comp(f,x,d):
    s={x}; st=[x]
    while st:
        a=st.pop()
        for u in adj[a]:
            if u not in s and f[eidx[(min(a,u),max(a,u))]]!=d: s.add(u); st.append(u)
    return s
rnd=random.Random(seed); forced=0; genuine=0; tested=0
for _ in range(ns):
    k=rnd.randint(2,maxs); Sp=rnd.sample(range(n),k)
    while True:
        vals=[rnd.randint(1,3) for _ in range(k-1)]; last=0
        for v in vals: last^=v
        if last: break
    b=[0]*n
    for v,c in zip(Sp,vals+[last]): b[v]=c
    R=realizations(S,b,20000)
    if not R or len(R)>=20000: continue
    for x in Sp:
        for d in (1,2,3):
            if d==b[x]: continue
            cov=set()
            for f in R: cov|=comp(f,x,d)
            for w in range(n):
                if b[w] or w in cov: continue
                tested+=1
                t=b[:]; t[x]^=d; t[w]^=d
                if realizations(S,t,1): genuine+=1; print('GENUINE fail: target admissible', {v:b[v] for v in Sp}, x,d,w, flush=True)
                else: forced+=1
print('graph',gi,'n',n,'uncovered (b,x,d,w):',tested,'forced (target non-admissible):',forced,'genuine:',genuine)
