"""Independent brute-force: all triples of triangle factors on [n] (F1 fixed), union graphs up to iso (pynauty),
compare with enum3plex.py output.  usage: python crosscheck_bf.py n file_lin.g6 file_gen.g6"""
import sys, itertools, networkx as nx
from pynauty import Graph, certificate
def factors(S):
    if not S: yield []; return
    a=S[0]
    for b,c in itertools.combinations(S[1:],2):
        rest=[x for x in S if x not in (a,b,c)]
        for f in factors(rest): yield [(a,b,c)]+f
def edges(f): return frozenset(frozenset(p) for t in f for p in itertools.combinations(t,2))
def cert(E,n):
    adj={i:[] for i in range(n)}
    for e in E:
        a,b=tuple(e); adj[a].append(b)
    return certificate(Graph(n,adjacency_dict=adj))
def certg6(line):
    g=nx.from_graph6_bytes(line.strip().encode()); return cert([frozenset(e) for e in g.edges()], g.number_of_nodes())
n=int(sys.argv[1]); F=[edges(f) for f in factors(list(range(n)))]
F1=F[0]; lin=set(); gen=set()
for i,A in enumerate(F):
    for B in F[i:]:
        U=F1|A|B; c=cert(U,n); gen.add(c)
        if not (F1&A or F1&B or A&B): lin.add(c)
el=set(certg6(l) for l in open(sys.argv[2]) if l.strip()); eg=set(certg6(l) for l in open(sys.argv[3]) if l.strip())
print('n',n,'#factors',len(F),'BF linear G-classes',len(lin),'enum',len(el),'equal',lin==el)
print('n',n,'BF general G-classes',len(gen),'enum',len(eg),'equal',gen==eg)
