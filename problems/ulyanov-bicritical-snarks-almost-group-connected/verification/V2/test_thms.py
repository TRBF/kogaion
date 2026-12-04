# SAT-based independent tests of Thm 2.1, 3.1, Cor 3.4, Thm 3.5, Lemma 3.6, Thm 4.3 on class-2 cubic graphs.
import sys, itertools, random, networkx as nx
from pysat.solvers import Cadical153
D='/Users/charlesdelort/kogaion/problems/ulyanov-bicritical-snarks-almost-group-connected/verification/V2/'
X={0:(0,0),1:(1,0),2:(0,1),3:(1,1)}
def addZ22(a,b): return {(0,0):0,(1,0):1,(0,1):2,(1,1):3}[(X[a][0]^X[b][0],X[a][1]^X[b][1])]
class Inst:
    def __init__(s,G):
        s.G=G; s.n=G.number_of_nodes(); s.E=list(G.edges()); s.m=len(s.E)
        s.inc={v:[] for v in G}
        for j,(u,v) in enumerate(s.E):
            s.inc[u].append((j,+1)); s.inc[v].append((j,-1))
        s.cache={}
    def var(s,j,a): return 3*j+a
    def adm(s,b,grp):
        key=(tuple(b),grp)
        if key in s.cache: return s.cache[key]
        S=Cadical153()
        for j in range(s.m):
            S.add_clause([s.var(j,a) for a in (1,2,3)])
            for a,c in itertools.combinations((1,2,3),2): S.add_clause([-s.var(j,a),-s.var(j,c)])
        for v in range(s.n):
            I=s.inc[v]
            for combo in itertools.product((1,2,3),repeat=len(I)):
                if grp=='Z22':
                    t=0
                    for a in combo: t=addZ22(t,a)
                else:
                    t=sum(sg*a for (j,sg),a in zip(I,combo))%4
                if t!=b[v]: S.add_clause([-s.var(j,a) for (j,sg),a in zip(I,combo)])
        r=S.solve(); S.delete(); s.cache[key]=r; return r
def colourable(H):
    E=list(H.edges()); 
    if not E: return True
    S=Cadical153(); var=lambda j,a:3*j+a+1
    for j in range(len(E)):
        S.add_clause([var(j,a) for a in range(3)])
    idx={}
    for j,(u,v) in enumerate(E):
        idx.setdefault(u,[]).append(j); idx.setdefault(v,[]).append(j)
    for v,L in idx.items():
        for j,k in itertools.combinations(L,2):
            for a in range(3): S.add_clause([-var(j,a),-var(k,a)])
    r=S.solve(); S.delete(); return r
fails=[]
def chk(cond,msg):
    if not cond: fails.append(msg); print('FAIL',msg,flush=True)
random.seed(1)
nmax=int(sys.argv[1]) if len(sys.argv)>1 else 14
tot=0
for n in range(int(sys.argv[2]) if len(sys.argv)>2 else 10,nmax+1,2):
    for line in open(D+f'cub{n}.g6','rb'):
        G=nx.from_graph6_bytes(line.strip())
        if colourable(G): continue
        tot+=1
        I=Inst(G); V=list(G)
        dist=dict(nx.all_pairs_shortest_path_length(G))
        col={}
        for u,v in itertools.combinations(V,2):
            col[(u,v)]=col[(v,u)]=colourable(G.subgraph([w for w in V if w not in (u,v)]))
        # Thm 2.1
        for u,v in itertools.combinations(V,2):
            r=[]
            for c in (1,2,3):
                b=[0]*n; b[u]=b[v]=c; r.append(I.adm(b,'Z22'))
                b=[0]*n; b[u]=c; b[v]=(-c)%4; r.append(I.adm(b,'Z4'))
            chk(all(x==col[(u,v)] for x in r), f'T2.1 {line.strip()} {u}{v} {r} {col[(u,v)]}')
        # Thm 3.1 and Cor 3.4
        bic=all(col.values())
        for tr in itertools.combinations(V,3):
            r=[]
            for p in itertools.permutations((1,2,3)):
                b=[0]*n
                for w,a in zip(tr,p): b[w]=a
                r.append(I.adm(b,'Z22'))
            for k in range(3):
                for o in (1,3):
                    b=[0]*n
                    for i,w in enumerate(tr): b[w]=2 if i==k else o
                    r.append(I.adm(b,'Z4'))
            chk(len(set(r))==1, f'T3.1 {line.strip()} {tr} {r}')
            for x,y in itertools.combinations(tr,2):
                z=[w for w in tr if w not in (x,y)][0]
                if col[(x,y)] and min(dist[z][x],dist[z][y])<=2:
                    chk(r[0], f'C3.4 {line.strip()} {tr}')
        # Thm 3.5 (connected 4-sets, all Z22 boundaries with supp exactly S) and Lemma 3.6
        for S4 in itertools.combinations(V,4):
            Hs=G.subgraph(S4)
            if nx.is_connected(Hs) and all(col[e] for e in Hs.edges()):
                for vals in itertools.product((1,2,3),repeat=4):
                    t=0
                    for a in vals: t=addZ22(t,a)
                    if t: continue
                    b=[0]*n
                    for w,a in zip(S4,vals): b[w]=a
                    chk(I.adm(b,'Z22'), f'T3.5 {line.strip()} {S4} {vals}')
        for (u,v) in G.edges():
            for x,y in itertools.combinations([w for w in V if w not in (u,v)],2):
                if not col[(x,y)]: continue
                for p in (1,2,3):
                    for q in (1,2,3):
                        if p==q: continue
                        b=[0]*n; b[x]=b[y]=p; b[u]=b[v]=q
                        chk(I.adm(b,'Z22'), f'L3.6 {line.strip()}')
        # Thm 4.3: random b4 with |T|<=2
        for _ in range(60):
            Tset=random.sample(V,2) if random.random()<0.7 else []
            beta=[random.randint(0,1) for _ in V]
            b4=[(1 if w in Tset else 0)+2*beta[w] for w in V]
            if sum(b4)%4: 
                w0=random.choice([w for w in V if w not in Tset]); beta[w0]^=1
                b4=[(1 if w in Tset else 0)+2*beta[w] for w in V]
            R=Tset[:1]
            b2=[(1 if w in Tset else 0)+2*(beta[w]^(1 if w in R else 0)) for w in V]
            chk(I.adm(b4,'Z4')==I.adm(b2,'Z22'), f'T4.3 {line.strip()} {b4} {b2}')
        print(n, line.strip().decode(), 'bicritical' if bic else 'non-bic', 'fails so far', len(fails), flush=True)
print('class2 graphs tested',tot,'fails',len(fails))
