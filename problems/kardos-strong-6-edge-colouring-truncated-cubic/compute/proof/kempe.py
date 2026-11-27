"""For 2-poles D (non-adjacent poles u,v) obtained from cubic graphs H by deleting an edge uv:
take many random strong 6-colourings of T(H); in aug-T(D) (edge g split into g_u, g_v) test whether
for some beta in A u B the (0,beta) Kempe component of g_u avoids g_v.  (0 := colour of g)."""
import sys, random, itertools, networkx as nx
from pysat.solvers import Solver
def build(edges):
    # returns T-vertex ids, T-edges list with tags
    inc={}
    for k,(u,v) in enumerate(edges):
        inc.setdefault(u,[]).append(k); inc.setdefault(v,[]).append(k)
    vid={}
    for v in inc:
        for k in inc[v]: vid[(v,k)]=len(vid)
    TE=[];tag=[]
    for v in inc:
        a,b,c=inc[v]
        for x,y,o in ((a,b,c),(a,c,b),(b,c,a)):
            TE.append((vid[(v,x)],vid[(v,y)])); tag.append(('int',v,o))
    for k,(u,v) in enumerate(edges):
        TE.append((vid[(u,k)],vid[(v,k)])); tag.append(('ext',k))
    return vid,TE,tag
def confl(TE,nv):
    adj=[set() for _ in range(nv)]
    for a,b in TE: adj[a].add(b); adj[b].add(a)
    inc=[[] for _ in range(nv)]
    for k,(a,b) in enumerate(TE): inc[a].append(k); inc[b].append(k)
    C=[set() for _ in TE]
    for k,(a,b) in enumerate(TE):
        for w in {a,b}|adj[a]|adj[b]:
            for j in inc[w]:
                if j!=k: C[k].add(j); C[j].add(k)
    return C
def colourings(TE,C,count,seed):
    m=len(TE); var=lambda e,c:6*e+c+1
    cl=[]
    for e in range(m):
        cl.append([var(e,c) for c in range(6)])
        for c in range(6):
            for d in range(c+1,6): cl.append([-var(e,c),-var(e,d)])
    for e in range(m):
        for f in C[e]:
            if f>e:
                for c in range(6): cl.append([-var(e,c),-var(f,c)])
    rng=random.Random(seed); out=[]
    S=Solver(name='cd15',bootstrap_with=cl)
    for _ in range(count):
        # random phases for diversity
        ph=[var(e,c)*(1 if rng.random()<0.3 else -1) for e in range(m) for c in range(6)]
        S.set_phases(ph)
        if not S.solve(): break
        mdl=set(x for x in S.get_model() if x>0)
        col=[next(c for c in range(6) if var(e,c) in mdl) for e in range(m)]
        out.append(col)
        S.add_clause([-var(e,col[e]) for e in range(m)])
    S.delete()
    return out
def test_pole(H,uv,ncol=30,seed=0):
    edges=[tuple(e) for e in H.edges()]
    k0=edges.index(uv) if uv in edges else edges.index((uv[1],uv[0]))
    vid,TE,tag=build(edges)
    nv=len(vid); C=confl(TE,nv)
    cols=colourings(TE,C,ncol,seed)
    u,v=edges[k0]
    gidx=[i for i,t in enumerate(tag) if t==('ext',k0)][0]
    # aug-T(D): split g into g_u (port (u,k0) to new vertex) and g_v
    TE2=[e for i,e in enumerate(TE) if i!=gidx]
    nu,nvv=nv,nv+1
    TE2.append((vid[(u,k0)],nu)); TE2.append((vid[(v,k0)],nvv))
    C2=confl(TE2,nv+2)
    gu,gv=len(TE2)-2,len(TE2)-1
    res=[]
    for col in cols:
        c2=[col[i] for i in range(len(TE)) if i!=gidx]+[col[gidx]]*2
        a=col[gidx]
        # exposed pairs at u (A) and v (B): colours of the two internal edges at port
        def exposed(w,port):
            return {c2[i] for i,(x,y) in enumerate(TE2[:-2]) if port in (x,y) and i< len(TE2)-2 and (x,y)!=TE2[gu]}-{a}
        A={c2[i] for i,(x,y) in enumerate(TE2) if vid[(u,k0)] in (x,y) and i not in (gu,gv)}
        B={c2[i] for i,(x,y) in enumerate(TE2) if vid[(v,k0)] in (x,y) and i not in (gu,gv)}
        assert len(A)==2 and len(B)==2 and a not in A|B and not (A&B)
        ok=[]
        for beta in sorted(A|B):
            # BFS in {a,beta} edges
            seen={gu}; st=[gu]
            while st:
                x=st.pop()
                for y in C2[x]:
                    if y not in seen and c2[y] in (a,beta): seen.add(y); st.append(y)
            ok.append(gv not in seen)
        res.append(any(ok))
    return res
if __name__=="__main__":
    fn=sys.argv[1]; lim=int(sys.argv[2]) if len(sys.argv)>2 else 10**9
    tot=0; bad=0
    for li,line in enumerate(open(fn)):
        if li>=lim: break
        H=nx.from_graph6_bytes(line.strip().encode())
        for uv in list(H.edges()):
            Hm=H.copy(); Hm.remove_edge(*uv)
            u,v=uv
            if nx.has_bridges(H) : continue
            # require non-adjacent poles in D (after deletion u,v non-adjacent automatically in simple H) and D connected
            if not nx.is_connected(Hm): continue
            r=test_pole(H,uv,ncol=10,seed=li)
            tot+=len(r); bad+=r.count(False)
            if r.count(False): print("FAILCOL",line.strip(),uv,r.count(False),len(r))
    print(fn,"colourings tested",tot,"no good beta",bad)
