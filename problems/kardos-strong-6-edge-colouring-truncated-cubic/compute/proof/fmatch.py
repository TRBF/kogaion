"""Sufficient 'F-matching' condition: bits t on edges (x_v^l = bit of v's type-l edge);
every edge uv of type i: x_u != x_v (i.e. differ in coord j or k); F = edges where they differ in exactly one coord;
require F to be a matching.  Then transpositions realise pi (Lemma)."""
import sys, networkx as nx, itertools
from pysat.solvers import Solver
from pysat.card import CardEnc
from paired import edge_colourings
def solve_fm(G,E,inc,tau):
    n=len(E); tv=lambda k:k+1
    def f(v,j):
        for k in inc[v]:
            if tau[k]==j: return k
    cl=[]; nxt=n+1
    fvar={}
    for k,(u,v) in enumerate(E):
        i=tau[k]; j,l=[z for z in range(3) if z!=i]
        a,b=tv(f(u,j)),tv(f(v,j)); c,d=tv(f(u,l)),tv(f(v,l))
        # eqj <-> a==b ; eql <-> c==d
        ej=nxt; el=nxt+1; nxt+=2
        cl+= [[-ej,-a,b],[-ej,a,-b],[ej,a,b],[ej,-a,-b]]
        cl+= [[-el,-c,d],[-el,c,-d],[el,c,d],[el,-c,-d]]
        cl.append([-ej,-el])         # not both equal
        fv=nxt; nxt+=1; fvar[k]=fv   # F-edge iff exactly one equal  <-> ej or el
        cl+= [[-fv,ej,el],[fv,-ej],[fv,-el]]
    for v in G:
        ks=inc[v]
        for x,y in itertools.combinations(ks,2): cl.append([-fvar[x],-fvar[y]])
    with Solver(name='cd15',bootstrap_with=cl) as S:
        return S.solve()
if __name__=="__main__":
    fn=sys.argv[1]; mode=sys.argv[2] if len(sys.argv)>2 else 'all'
    tot=bad=0; gb=0; gsome_ok=0; gcount=0
    for line in open(fn):
        G=nx.from_graph6_bytes(line.strip().encode())
        E,inc,cols=edge_colourings(G)
        if not cols: continue
        gcount+=1; b=0; ok=False
        for tau in cols:
            tot+=1
            r=solve_fm(G,E,inc,tau)
            if r: ok=True
            else: b+=1
            if mode=='any' and ok: break
        bad+=b; gb+= (b>0); gsome_ok+=ok
        if not ok: print("NO TAU WORKS",line.strip())
    print(fn,"class1 graphs",gcount,"taus",tot,"bad taus",bad,"graphs with bad tau",gb,"graphs with some good tau",gsome_ok)
