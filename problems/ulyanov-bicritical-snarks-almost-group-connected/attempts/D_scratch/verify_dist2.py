"""Literal check of the Distance-2 KC proof (Theorem D2) and of Lemma E (distance-3 Case A):
for EVERY realization f of c(1_x+1_y) (up to a cap), and every z at distance exactly 2 from x
(z not adjacent to y, z != y), run the constructive procedure of the proof and assert it returns
(f', d) with d != c, f' a realization of the same boundary, z in K_d(f').
Usage: verify_dist2.py file.g6 idx [cap]"""
import sys, itertools, networkx as nx
from kc_lib import *

def swap(f, edges, a, b):
    g=dict(f)
    for e in edges:
        if g[e]==a: g[e]=b
        elif g[e]==b: g[e]=a
    return g

def comp_edges(G,f,s,cols):
    S=comp(G,f,s,cols)
    return S,[ekey(a,u) for a in S for u in G[a] if a<u and u in S and f[ekey(a,u)] in cols] + \
             [ekey(a,u) for a in S for u in G[a] if a>u and u in S and f[ekey(a,u)] in cols and False]

def check_real(G,f,c,x,y):
    for v in G:
        b=bnd(G,f,v)
        if v in (x,y): assert b==c
        else: assert b==-1

def proc_d2(G,f,c,x,y,w,z):
    a=f[ekey(x,w)]; b=f[ekey(w,z)]; t=3-a-b
    if c!=t:
        d=t; return f,d,'direct'
    # c == t: W = component of H_a containing w
    S,E=comp_edges(G,f,w,{b,c})
    if x in S or y in S: return f,a,'W=K_a'
    f1=swap(f,E,b,c); return f1,b,'switch'

def proc_E(G,f,c,x,y,w,v,z):
    """Lemma E for path x-w-v-z with f(xw)=c."""
    assert f[ekey(x,w)]==c
    dp=f[ekey(w,v)]; d=3-c-dp
    if f[ekey(v,z)]!=d: return f,d,'direct'
    S,E=comp_edges(G,f,v,{c,d})
    if x in S or y in S: return f,dp,'R=K'
    assert w not in S
    return swap(f,E,c,d),d,'switch'

path=sys.argv[1]; idx=int(sys.argv[2]); cap=int(sys.argv[3]) if len(sys.argv)>3 else 200
lines=[l.strip() for l in open(path,'rb') if l.strip()]
G=nx.convert_node_labels_to_integers(nx.from_graph6_bytes(lines[idx])); n=G.number_of_nodes()
cnt={}; caseA=0
for x,y in itertools.permutations(range(n),2):
    k=0
    for f,c in realizations(G,x,y):
        k+=1
        if k>cap: break
        for w in G[x]:
            if w==y: continue
            for z in G[w]:
                if z in (x,y) or G.has_edge(z,x) or G.has_edge(z,y): continue
                f1,d,how=proc_d2(G,f,c,x,y,w,z)
                assert d!=c; check_real(G,f1,c,x,y); assert z in comp(G,f1,x,{0,1,2}-{d})
                cnt[how]=cnt.get(how,0)+1
                if f[ekey(x,w)]==c:
                    for v2 in G[z]:
                        pass
            if f[ekey(x,w)]==c:
                for v in G[w]:
                    if v in (x,y): continue
                    for z in G[v]:
                        if z in (x,y,w) : continue
                        f1,d,how=proc_E(G,f,c,x,y,w,v,z)
                        assert d!=c; check_real(G,f1,c,x,y); assert z in comp(G,f1,x,{0,1,2}-{d}),(x,y,w,v,z)
                        caseA+=1
print(path.split('/')[-1],idx,'n',n,'D2 cases',cnt,'LemmaE caseA checks',caseA,'ALL PASSED')
