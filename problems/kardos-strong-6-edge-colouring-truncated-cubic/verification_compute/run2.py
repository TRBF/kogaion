from states import *
import time
diamond=[(0,1),(0,2),(1,2),(1,3),(2,3)]  # poles 0,3
def add_rung(edges,n,p,q):
    u,v=n,n+1
    return edges+[(u,p),(v,q),(u,v)], n+2, u, v
t=time.time()
S0=St(diamond,4,0,3); print("St(diamond)",len(S0),time.time()-t)
e1,n1,u1,v1=add_rung(diamond,4,0,3)
S1=St(e1,n1,u1,v1); print("St(diamond+rung)",len(S1),"Phi match:",S1==Phi(S0))
e2,n2,u2,v2=add_rung(e1,n1,u1,v1)
S2=St(e2,n2,u2,v2); print("St(diamond+2rung)",len(S2),"Phi match:",S2==Phi(S1))
e3,n3,u3,v3=add_rung(e2,n2,u2,v2)
S3=St(e3,n3,u3,v3); print("St(diamond+3rung)",len(S3),"Phi match:",S3==Phi(S2))
Cset={s for s in ALL if s[0]==s[2] and not (s[1]&s[3])}
print("C subset St(diamond):",Cset<=S0)
# closure of diamond is K4 -> good, so C must be in St(diamond): consistent above.
# 6-vertex 2-poles: enumerate by brute force all graphs on 6 vertices deg seq (3,3,3,3,2,2), connected
import networkx as nx
from itertools import combinations
pairs=list(combinations(range(6),2))
found=[]
for es in combinations(pairs,8):
    deg=[0]*6
    for a,b in es: deg[a]+=1; deg[b]+=1
    if sorted(deg)!=[2,2,3,3,3,3]: continue
    G=nx.Graph(es)
    if not nx.is_connected(G): continue
    if any(nx.is_isomorphic(G,H) for H in found): continue
    found.append(G)
print("6-vertex 2-poles up to iso:",len(found))
for G in found:
    poles=[v for v in G if G.degree(v)==2]
    p,q=poles; es=list(G.edges())
    S=St(es,6,p,q)
    Sr=St(*add_rung(es,6,p,q)[0:2], *add_rung(es,6,p,q)[2:4])
    adj=G.has_edge(p,q)
    print(" 2-pole edges",es,"poles adj",adj,"|St|",len(S),"C sub",Cset<=S, "Gw-state", any(s[0]!=s[2] and not(s[1]&s[3]==frozenset() and s[0] not in s[3] and s[2] not in s[1]) and s[1]!=s[3] for s in S), "Phi ok", Phi(S)==Sr)
