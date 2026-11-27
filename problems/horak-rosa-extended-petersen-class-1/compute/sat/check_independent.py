# Independent checker: rebuilds XP(2n,S) with networkx from the definition, using
# vertex labels (x,layer); maps the solver's integer labels (x + n*(layer-1)) back;
# checks: graph equality, 2n vertices, (2k+1)-regular, every edge coloured with a colour in
# range(2k+1), properness, and (for full orbit coverage) that every k-subset S is equivalent
# to some solved representative via an explicitly constructed isomorphism check.
import sys,json,itertools,networkx as nx
from math import gcd
def build(k,S):
    n=4*k+1; G=nx.Graph()
    Sbar=[d for d in range(1,2*k+1) if d not in S]
    for x in range(n):
        for y in range(n):
            if x==y: continue
            dd=min((x-y)%n,(y-x)%n)
            if dd in S: G.add_edge((x,1),(y,1))
            if dd in Sbar: G.add_edge((x,2),(y,2))
        G.add_edge((x,1),(x,2))
    return G
def lab(v,n): return (v%n, 1 if v<n else 2)
bad=0; cnt=0; covered={}
for fn in sys.argv[1:]:
    for line in open(fn):
        r=json.loads(line); k=r['k']; n=4*k+1; S=set(r['S']); D=2*k+1
        G=build(k,S)
        assert G.number_of_nodes()==2*n
        assert all(d==D for _,d in G.degree())
        if not r['sat']:
            print('UNSAT record',k,sorted(S)); continue
        H=nx.Graph()
        for (u,v),c in zip(r['edges'],r['colour']):
            H.add_edge(lab(u,n),lab(v,n),c=c)
        ok = set(map(frozenset,H.edges()))==set(map(frozenset,G.edges())) and H.number_of_edges()==G.number_of_edges()
        for v in H:
            cs=[H[v][w]['c'] for w in H[v]]
            ok = ok and len(cs)==len(set(cs)) and all(0<=c<D for c in cs)
        cnt+=1
        if not ok: bad+=1; print('FAIL',k,sorted(S))
        covered.setdefault(k,set()).add(tuple(sorted(S)))
# coverage: each k-subset maps to a covered rep via a unit a and/or complement; verify the map is a graph isomorphism for a sample, and existence for all
for k,reps in covered.items():
    n=4*k+1; full=set(range(1,2*k+1)); miss=0
    for S in itertools.combinations(range(1,2*k+1),k):
        found=None
        for a in range(1,n):
            if gcd(a,n)!=1: continue
            T=set(min(a*s%n,(-a*s)%n) for s in S)
            for comp in (False,True):
                U=tuple(sorted(full-T if comp else T))
                if U in reps: found=(a,comp,U); break
            if found: break
        if not found: miss+=1; continue
        if k<=5:  # explicitly verify the isomorphism map
            a,comp,U=found; G1=build(k,set(S)); G2=build(k,set(U))
            f=lambda v:((a*v[0])%n, (3-v[1]) if comp else v[1])
            assert all(G2.has_edge(f(u),f(v)) for u,v in G1.edges()) and G1.number_of_edges()==G2.number_of_edges()
    print(f'k={k}: reps checked={len(reps)}, all {sum(1 for _ in itertools.combinations(range(2*k),k))} subsets covered, missing={miss}')
print('colourings checked',cnt,'failures',bad)
