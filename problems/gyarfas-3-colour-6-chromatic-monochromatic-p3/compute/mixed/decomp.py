"""Test whether E(G) splits into 3 P3-free graphs (P3 = path with 3 edges).
Usage: python decomp.py file.g6  -> prints summary; writes any decomposable graph to <file>.decomposable.json"""
import sys, json, itertools, networkx as nx
from pysat.solvers import Cadical153

def decompose(g):
    E = [tuple(sorted(e)) for e in g.edges()]
    idx = {e:i for i,e in enumerate(E)}
    var = lambda i,c: 3*i+c+1
    cl = []
    for i in range(len(E)):
        cl.append([var(i,c) for c in range(3)])
        for c,d in itertools.combinations(range(3),2): cl.append([-var(i,c),-var(i,d)])
    eid = lambda a,b: idx[(a,b) if a<b else (b,a)]
    for b,c in E:
        for (x,y) in ((b,c),(c,b)):
            for a in g[x]:
                if a==y: continue
                for d in g[y]:
                    if d==x or d==a: continue
                    if a<d or True:
                        e1,e2,e3 = eid(a,x),eid(x,y),eid(y,d)
                        for col in range(3): cl.append([-var(e1,col),-var(e2,col),-var(e3,col)])
    if E: cl.append([var(0,0)])
    s = Cadical153(bootstrap_with=cl)
    if s.solve():
        m = set(l for l in s.get_model() if l>0)
        return {str(c):[E[i] for i in range(len(E)) if var(i,c) in m] for c in range(3)}
    return None

if __name__=='__main__':
    fn = sys.argv[1]; found=[]; cnt=0
    for line in open(fn):
        line=line.strip()
        if not line: continue
        cnt+=1
        g = nx.from_graph6_bytes(line.encode())
        r = decompose(g)
        if r is not None: found.append({'g6':line,'classes':r})
    print(fn, 'graphs', cnt, 'decomposable', len(found))
    if found: json.dump(found, open(fn+'.decomposable.json','w'))
