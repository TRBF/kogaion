"""Random Cayley graphs Cay(G,S) of non-cyclic groups of order 8..32 (tables from GAP, groups.g),
|S| in {D, D+1}, D=ceil(n/2), S inverse-closed. Writes fam/cayley.g6 (with tags in fam/cayley.tags)."""
import random, ast, sys
import networkx as nx
sys.path.insert(0,'.'); from g6util import g6
R=random.Random(7); out=[]; tags=[]
for line in open('groups_tables.txt'):
    n,i,rest=line.split(' ',2); n=int(n); i=int(i); T=ast.literal_eval(rest)
    T=[[x-1 for x in row] for row in T]
    e=[a for a in range(n) if all(T[a][b]==b for b in range(n))][0]
    inv=[[b for b in range(n) if T[a][b]==e][0] for a in range(n)]
    classes=[]; seen=set()
    for a in range(n):
        if a==e or a in seen: continue
        c=frozenset({a,inv[a]}); seen|=c; classes.append(c)
    D=(n+1)//2; got=set()
    for t in range(4000):
        target=R.choice([D,D,D+1])
        cl=classes[:]; R.shuffle(cl); S=set()
        for c in cl:
            if len(S)+len(c)<=target: S|=c
            if len(S)==target: break
        if len(S)!=target or len(S)>=n-1: continue
        fs=frozenset(S)
        if fs in got: continue
        got.add(fs)
        G=nx.Graph(); G.add_nodes_from(range(n))
        for a in range(n):
            for s in S: G.add_edge(a,T[a][s])
        out.append(g6(G)); tags.append(f'{n} {i} {sorted(S)}')
        if len(got)>=1500: break
open('fam/cayley.g6','w').write('\n'.join(out)+'\n'); open('fam/cayley.tags','w').write('\n'.join(tags)+'\n')
print(len(out))
