import itertools, sys, pickle
from tcore import *
O = range(6)
PERMS = list(itertools.permutations(O))
def fs(*x): return frozenset(x)
ALL = [(a,frozenset(A),b,frozenset(B)) for a in O for A in itertools.combinations([c for c in O if c!=a],2)
       for b in O for B in itertools.combinations([c for c in O if c!=b],2)]
assert len(ALL)==3600
def perm_state(s,p): a,A,b,B=s; return (p[a],frozenset(p[x] for x in A),p[b],frozenset(p[x] for x in B))
def orbit_closure(S):
    out=set()
    for s in S:
        for p in PERMS: out.add(perm_state(s,p))
    return out

def port_edges(E, pole):
    port=(pole,('pend',pole))
    return [i for i,(x,y) in enumerate(E) if (x==port or y==port) and ('leaf',pole) not in (x,y)]

def St(edges, n, p, q):
    E, pend = truncate(edges, n, poles=(p,q))
    C = conflict_graph(E)
    pe, qe = port_edges(E,p), port_edges(E,q)
    assert len(pe)==2 and len(qe)==2
    base=set()
    for b in O:
        for B in itertools.combinations([c for c in O if c!=b],2):
            dom=[None]*len(E)
            dom[pend[p]]={0}; dom[pe[0]]={1,2}; dom[pe[1]]={1,2}
            dom[pend[q]]={b}; dom[qe[0]]=set(B); dom[qe[1]]=set(B)
            col=colour(C,dom)
            if col is not None:
                assert check(C,col)
                base.add((0,fs(1,2),b,frozenset(B)))
    return orbit_closure(base)

# local states at a vertex with 3 ports
LOCAL=[]
for c in itertools.permutations(O,3):
    I=[x for x in O if x not in c]
    for h in itertools.permutations(I):
        LOCAL.append((c, tuple(frozenset(y for y in I if y!=h[i]) for i in range(3))))
assert len(LOCAL)==720

def Phi(S):
    """ports of u: (0 dangling, 1 to x, 2 to v); v: (0 dangling, 1 to y, 2 to u). S states at (x,y)."""
    idx={}
    for (a,A,b,B) in S: idx.setdefault((a,b),[]).append((A,B))
    byr={}
    for (c,P) in LOCAL: byr.setdefault(c[2],[]).append((c,P))
    out=set()
    for (cu,Pu) in LOCAL:
        for (cv,Pv) in byr[cu[2]]:
            if Pu[2]&Pv[2]: continue
            L=idx.get((cu[1],cv[1]))
            if not L: continue
            for A,B in L:
                if not (A&Pu[1]) and not (B&Pv[1]):
                    out.add((cu[0],Pu[0],cv[0],Pv[0])); break
    return out

def kind(s):
    a,A,b,B=s; return (a==b, len(A&B), a in B, b in A)
