"""Verify below-threshold rc>=3 graphs: delta, diameter, and rc>=3 by
   (n<=8) exhaustive enumeration of all 2^|E| colourings, (n>=9) CaDiCaL UNSAT + drat-trim.
   Encoding (no symmetry breaking): vars x_e; for each nonadjacent pair, aux y_w per common nbr,
   y_w -> (x_a v x_b), y_w -> (-x_a v -x_b); clause OR_w y_w."""
import sys, subprocess, itertools, numpy as np, networkx as nx, os
CAD='/data/code/conjecturesgobrr/tools/cadical/build/cadical'
DT='/data/code/conjecturesgobrr/tools/drat-trim/drat-trim'
def data(G):
    E=sorted(tuple(sorted(e)) for e in G.edges()); idx={e:i for i,e in enumerate(E)}
    cons=[]
    for u,v in itertools.combinations(sorted(G.nodes()),2):
        if G.has_edge(u,v): continue
        W=[w for w in G.nodes() if G.has_edge(u,w) and G.has_edge(w,v)]
        cons.append([(idx[tuple(sorted((u,w)))],idx[tuple(sorted((w,v)))]) for w in W])
    return E,cons
def brute(E,cons):
    m=len(E); N=1<<m; cnt=0
    for start in range(0,N,1<<20):
        c=np.arange(start,min(N,start+(1<<20)),dtype=np.int64)
        ok=np.ones(len(c),bool)
        for con in cons:
            s=np.zeros(len(c),bool)
            for a,b in con: s|=((c>>a)&1)!=((c>>b)&1)
            ok&=s
        cnt+=int(ok.sum())
    return cnt
def sat(name,E,cons):
    m=len(E); nv=m; cl=[]
    for con in cons:
        ys=[]
        for a,b in con:
            nv+=1; y=nv; ys.append(y)
            cl.append([-y,a+1,b+1]); cl.append([-y,-(a+1),-(b+1)])
        cl.append(ys)
    f=f'cnf/{name}.cnf'; os.makedirs('cnf',exist_ok=True)
    with open(f,'w') as fh:
        fh.write(f'p cnf {nv} {len(cl)}\n')
        for c in cl: fh.write(' '.join(map(str,c))+' 0\n')
    r=subprocess.run([CAD,'-q','--no-binary',f,f'cnf/{name}.drat'],capture_output=True,text=True)
    st=[l for l in r.stdout.splitlines() if l.startswith('s ')]
    d=subprocess.run([DT,f,f'cnf/{name}.drat'],capture_output=True,text=True)
    ver='s VERIFIED' in d.stdout
    return st[0] if st else r.stdout[-200:], ver
for fn in sys.argv[1:]:
    for i,line in enumerate(open(fn)):
        g6=line.split()[0]
        G=nx.from_graph6_bytes(g6.encode()); n=G.number_of_nodes()
        delta=min(d for _,d in G.degree()); diam=nx.diameter(G)
        E,cons=data(G)
        res=f'{g6} n={n} delta={delta} need={(n+1)//2-1} diam={diam} m={len(E)}'
        if n<=8:
            res+=f' brute_valid={brute(E,cons)}'
        else:
            st,ver=sat(f'n{n}_{i}',E,cons); res+=f' {st} drat={"VERIFIED" if ver else "FAIL"}'
        print(res,flush=True)
