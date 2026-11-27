import sys,subprocess
sys.path.insert(0,'..'); sys.path.insert(0,'.')
from xp_common import xp_edges,orbits
from collections import deque
def bfs_order(k,E):
    n=4*k+1; adj={}
    for i,(u,v) in enumerate(E): adj.setdefault(u,[]).append(i); adj.setdefault(v,[]).append(i)
    seen=[0]; q=deque([0]); vis={0}; order=[]; done=set()
    while q:
        u=q.popleft()
        for i in adj[u]:
            if i not in done: done.add(i); order.append(E[i])
            w=E[i][0]+E[i][1]-u
            if w not in vis: vis.add(w); q.append(w)
    return order
k=int(sys.argv[1]); tl=sys.argv[2]
for S in sorted(orbits(k)):
    E=bfs_order(k,xp_edges(k,S))
    inp=f"{8*k+2} {len(E)} {2*k+1}\n"+"\n".join(f"{u} {v}" for u,v in E)
    r=subprocess.run(['./count/cnt',tl],input=inp,capture_output=True,text=True)
    print(k,S,r.stdout.strip(),flush=True)
