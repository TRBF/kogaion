"""Check (IC) for all 2-poles D on m vertices (two degree-2 vertices, non-adjacent, D connected,
closure D+uv bridgeless): St(D) contains a state with a!=b that is not a partition state.
Also records full orbit-type content of St(D)."""
import sys, subprocess, networkx as nx
from polestates import states
from k1 import orb, reps, kind
idx={o:i for i,o in enumerate(reps)}
GOOD={1,4,6,7,8,9,10,11}
m=int(sys.argv[1]); e=(3*m-2)//2
out=subprocess.run(['/data/code/conjecturesgobrr/tools/nauty2_8_9/geng','-cq','-d2','-D3',str(m),f'{e}:{e}'],capture_output=True,text=True).stdout.split()
cnt=0; bad=0; types={}
for g6 in out:
    D=nx.from_graph6_bytes(g6.encode())
    d2=[w for w in D if D.degree(w)==2]
    if len(d2)!=2: continue
    u,v=d2
    if D.has_edge(u,v): continue
    H=D.copy(); H.add_edge(u,v)
    if nx.has_bridges(H): continue
    cnt+=1
    S=states(D,u,v)
    ot=tuple(sorted(set(idx[orb[s]] for s in S)))
    types[ot]=types.get(ot,0)+1
    if not (set(ot)&GOOD): bad+=1; print("IC FAILS",g6)
print("m",m,"2-poles (non-adj poles, bridgeless closure):",cnt,"IC failures:",bad)
for t,c in types.items(): print("  orbit types",t,"count",c,"#states",sum(len(reps[i]) for i in t))
