"""Test the 'paired' scheme: colours (i,t), i = type from a proper 3-edge-colouring tau of G,
t a bit per edge; internal palette at v = bit-complements; h_v(port of type i) = colour of type pi_v(i).
Condition per edge e=uv of type i: i in {pi_u(i),pi_v(i)}; for j != i with t(f_u^j)==t(f_v^j): j in {pi_u(i),pi_v(i)}."""
import sys, itertools, networkx as nx
from pysat.solvers import Solver
P3=list(itertools.permutations(range(3)))
def edge_colourings(G, limit=None):
    E=[tuple(sorted(e)) for e in G.edges()]
    inc={v:[] for v in G}
    for k,(u,v) in enumerate(E): inc[u].append(k); inc[v].append(k)
    col=[-1]*len(E)
    v0=min(G)
    for c,k in enumerate(inc[v0]): col[k]=c
    order=sorted(range(len(E)),key=lambda k:(min(nx.shortest_path_length(G,v0,E[k][0]),nx.shortest_path_length(G,v0,E[k][1]))))
    order=[k for k in order if col[k]<0]
    out=[]
    def rec(idx):
        if limit and len(out)>=limit: return
        if idx==len(order): out.append(col[:]); return
        k=order[idx]; u,v=E[k]
        used={col[j] for j in inc[u]+inc[v] if col[j]>=0}
        for c in range(3):
            if c not in used:
                col[k]=c; rec(idx+1); col[k]=-1
    rec(0)
    return E,inc,out
def solve_paired(G,E,inc,tau):
    n=len(E); V=sorted(G)
    tv=lambda k:k+1
    pv={}; nxt=n+1
    for v in V:
        for s in range(6): pv[(v,s)]=nxt; nxt+=1
    cl=[]
    for v in V:
        cl.append([pv[(v,s)] for s in range(6)])
        for s in range(6):
            for r in range(s+1,6): cl.append([-pv[(v,s)],-pv[(v,r)]])
    def f(v,j):
        for k in inc[v]:
            if tau[k]==j: return k
    for k,(u,v) in enumerate(E):
        i=tau[k]
        for su,sigma in enumerate(P3):
            for sv,rho in enumerate(P3):
                X={sigma[i],rho[i]}
                pre=[-pv[(u,su)],-pv[(v,sv)]]
                if i not in X: cl.append(pre); continue
                for j in range(3):
                    if j==i or j in X: continue
                    a,b=tv(f(u,j)),tv(f(v,j))
                    cl.append(pre+[a,b]); cl.append(pre+[-a,-b])
    with Solver(name='cd15',bootstrap_with=cl) as S:
        if S.solve():
            m=set(x for x in S.get_model() if x>0)
            bits=[1 if tv(k) in m else 0 for k in range(n)]
            pis={v:P3[[s for s in range(6) if pv[(v,s)] in m][0]] for v in V}
            return bits,pis
    return None
def check_strong(G,E,inc,tau,bits,pis):
    # build explicit colouring of T(G) and verify strong condition from scratch
    col={}
    TV={}
    for k,(u,v) in enumerate(E):
        TV[(u,k)]=len(TV); TV[(v,k)]=len(TV)
    Tedges=[]; colours=[]
    for k,(u,v) in enumerate(E):
        Tedges.append((TV[(u,k)],TV[(v,k)])); colours.append((tau[k],bits[k]))
    for v in G:
        ports={tau[k]:k for k in inc[v]}
        for i in range(3):
            j=pis[v][i]
            # internal edge opposite port of type i joins the other two ports
            others=[ports[x] for x in range(3) if x!=i]
            Tedges.append((TV[(v,others[0])],TV[(v,others[1])]))
            colours.append((j,1-bits[ports[j]]))
    adj={}
    for a,b in Tedges: adj.setdefault(a,set()).add(b); adj.setdefault(b,set()).add(a)
    for x in range(len(Tedges)):
        a,b=Tedges[x]; nb={a,b}|adj[a]|adj[b]
        for y in range(x+1,len(Tedges)):
            c,d=Tedges[y]
            if (c in nb or d in nb) and colours[x]==colours[y]: return False
    return True
if __name__=="__main__":
    fn=sys.argv[1]
    stats={'class2':0,'ok':0,'fail':0}
    fails=[]
    for line in open(fn):
        line=line.strip()
        G=nx.from_graph6_bytes(line.encode())
        E,inc,cols=edge_colourings(G)
        if not cols: stats['class2']+=1; continue
        found=False
        for tau in cols:
            r=solve_paired(G,E,inc,tau)
            if r:
                assert check_strong(G,E,inc,tau,*r)
                found=True; break
        if found: stats['ok']+=1
        else: stats['fail']+=1; fails.append((line,len(cols)))
    print(fn,stats)
    for f in fails[:20]: print("FAIL",f)
