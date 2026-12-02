"""Test strong GKC (SGKC): for admissible b', x in supp b', d notin {0,b'(x)}:
exists realization f' with comp_x(H_d(f')) containing every vertex outside supp b'.
Also records whether b' has a vertex of value d (the case where SGKC propagates by Lemma E-propagation).
Usage: sgkc.py file.g6 index nsamples seed maxsupp [limit]"""
import sys, random
import networkx as nx
from ekc import setup, realizations
path, gi, ns, seed, maxs = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
limit = int(sys.argv[6]) if len(sys.argv)>6 else 20000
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
rnd=random.Random(seed)
st={True:[0,0],False:[0,0]}; inexact=0; fails=[]
for _ in range(ns):
    k=rnd.randint(2,maxs); Sp=rnd.sample(range(n),k)
    while True:
        vals=[rnd.randint(1,3) for _ in range(k-1)]; last=0
        for v in vals: last^=v
        if last: break
    b=[0]*n
    for v,c in zip(Sp,vals+[last]): b[v]=c
    R=realizations(S,b,limit)
    if not R: print('NON-ADMISSIBLE b', {v:b[v] for v in Sp}); continue
    if len(R)>=limit: inexact+=1
    out=set(v for v in range(n) if b[v]==0)
    for x in Sp:
        for d in (1,2,3):
            if d==b[x]: continue
            hasd=any(b[v]==d for v in Sp)
            ok=any(out<=comp(f,x,d) for f in R)
            st[hasd][0]+=1
            if not ok:
                st[hasd][1]+=1
                if len(fails)<6: fails.append(({v:b[v] for v in Sp},x,d,len(R)))
print('graph',gi,'n',n,'SGKC [tested,fails] with d-vertex:',st[True],'without:',st[False],'inexact(b) samples:',inexact)
for f in fails: print('  FAIL',f)
