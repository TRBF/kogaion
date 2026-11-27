"""Generate structured / random test families with delta >= ceil(n/2), non-complete.
Writes fam/<name>.g6.  usage: python families.py <seed>"""
import sys, random, itertools, math
import networkx as nx
sys.path.insert(0,'.')
from g6util import circ, g6
seed=int(sys.argv[1]) if len(sys.argv)>1 else 1
SEC=set(sys.argv[2].split(',')) if len(sys.argv)>2 else {'1','2','3','4','5','6'}
R=random.Random(seed)
def ok(G):
    n=G.number_of_nodes(); return min(d for _,d in G.degree())>=(n+1)//2 and G.number_of_edges()<n*(n-1)//2
def write(name,graphs):
    with open(f'fam/{name}.g6','w') as f:
        for G in graphs:
            assert ok(G); f.write(g6(G)+'\n')
    print(name,len(graphs))

if "1" in SEC:
    # 1. circulants, all connection sets with degree in {D, D+1}, D=ceil(n/2), up to multipliers
    out=[]
    for n in range(5,31):
        D=(n+1)//2; half=n//2; seen=set()
        units=[a for a in range(1,n) if math.gcd(a,n)==1]
        for r in range(1,half+1):
            for S in itertools.combinations(range(1,half+1),r):
                deg=sum(1 if 2*s==n else 2 for s in S)
                if deg not in (D,D+1,D+2) or deg>=n-1: continue
                canon=min(tuple(sorted(min(a*s%n,n-a*s%n) for s in S)) for a in units)
                if canon in seen: continue
                seen.add(canon); out.append(circ(n,S))
    write('circulants',out)
    
if "2" in SEC:
    # 2. C_{4k+1}^k plus a random (minimal-ish) edge cover of its complement
    out=[]
    for k in (2,3,4,5,6):
        n=4*k+1; H=circ(n,range(1,k+1)); comp=nx.complement(H)
        for t in range(3000 if k<=4 else 1500):
            G=H.copy(); E=list(comp.edges()); R.shuffle(E); deg={v:0 for v in G}
            for (a,b) in E:
                if deg[a]==0 or deg[b]==0: G.add_edge(a,b); deg[a]+=1; deg[b]+=1
            out.append(G)
    write('circ4k1_plus_cover',out)
    
if "3" in SEC:
    # 3. random regular / near-regular graphs, n=13..24, degree D or D+1
    out=[]
    for n in range(13,25):
        D=(n+1)//2
        for t in range(1500):
            d=D if (n*D)%2==0 else D+1
            if t%3==2 and (n*(D+1))%2==0: d=D+1
            G=nx.random_regular_graph(d,n,seed=R.randrange(10**9))
            if ok(G): out.append(G)
    write('random_regular',out)
    
if "4" in SEC:
    # 4. random graphs repaired to min degree D: G(n,p) with p ~ 0.5, then add random edges at deficient vertices
    out=[]
    for n in range(13,25):
        D=(n+1)//2
        for t in range(1500):
            p=R.uniform(0.35,0.55)
            G=nx.gnp_random_graph(n,p,seed=R.randrange(10**9))
            while True:
                low=[v for v in G if G.degree(v)<D]
                if not low: break
                v=R.choice(low); cand=[u for u in G if u!=v and not G.has_edge(u,v)]
                cand.sort(key=lambda u:(G.degree(u)>=D, R.random()))  # prefer deficient partners
                G.add_edge(v,cand[0])
            if ok(G): out.append(G)
    write('random_repaired',out)
    
if "5" in SEC:
    # 5. near K_{m,m}: complete bipartite minus random sparse bipartite H, plus random edges inside parts to restore degree >= m
    #    near 2K_m: two cliques plus sparse bipartite connections (each vertex >=1 cross edge), minus sparse inside edges compensated by cross edges
    out=[];out2=[]
    for m in range(6,13):
        n=2*m
        for t in range(1500):
            G=nx.complete_bipartite_graph(m,m); A=range(m); B=range(m,2*m)
            r=R.choice([1,1,2,2,3])
            for v in A:   # remove up to r random cross edges per vertex
                for u in R.sample(list(B),R.randint(0,r)):
                    if G.has_edge(v,u): G.remove_edge(v,u)
            for _ in range(R.randint(0,m)):   # optional extra inside edges
                part=R.choice([list(A),list(B)]); a,b=R.sample(part,2); G.add_edge(a,b)
            while True:
                low=[v for v in G if G.degree(v)<m]
                if not low: break
                v=low[0]; part=list(A) if v<m else list(B)
                cand=[u for u in part if u!=v and not G.has_edge(u,v)] or [u for u in G if u!=v and not G.has_edge(u,v)]
                cand.sort(key=lambda u:(G.degree(u)>=m, R.random())); G.add_edge(v,cand[0])
            if ok(G): out.append(G)
            # near 2K_m
            G=nx.disjoint_union(nx.complete_graph(m),nx.complete_graph(m))
            for _ in range(R.randint(0,m)):   # delete some inside edges
                part=R.choice([list(range(m)),list(range(m,2*m))]); a,b=R.sample(part,2)
                if G.has_edge(a,b): G.remove_edge(a,b)
            perm=list(range(m,2*m)); R.shuffle(perm)
            for i in range(m): G.add_edge(i,perm[i])   # perfect matching across
            for _ in range(R.randint(0,m//2)):
                G.add_edge(R.randrange(m),R.randrange(m,2*m))
            while True:
                low=[v for v in G if G.degree(v)<m]
                if not low: break
                v=low[0]; other=list(range(m,2*m)) if v<m else list(range(m))
                cand=[u for u in other if not G.has_edge(u,v)]
                cand.sort(key=lambda u:(G.degree(u)>=m, R.random())); G.add_edge(v,cand[0])
            if ok(G): out2.append(G)
    write('near_Kmm',out); write('near_2Km',out2)
    
if "6" in SEC:
    # 6. odd n: sub-threshold extremal circulant C_n^{(n-1)/4}-like graphs, i.e. all (n-1)/2-regular circulants with rc>=3 are
    #    handled in circ4k1_plus_cover; also complements of random ((n-1)/2 - 1 or n/2-1)-regular graphs (= delta-regular graphs of degree D)
    out=[]
    for n in range(13,31):
        D=(n+1)//2; d=n-1-D   # complement degree
        for t in range(300):
            dd=d if (n*d)%2==0 else d-1
            if dd<1: continue
            H=nx.random_regular_graph(dd,n,seed=R.randrange(10**9))
            G=nx.complement(H)
            if ok(G) and nx.is_connected(G): out.append(G)
    write('complement_regular',out)
    
