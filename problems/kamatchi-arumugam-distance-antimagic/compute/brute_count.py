# Independent exact counter: reads graph6 via networkx, counts all n! labellings with distinct open-nbhd sums.
import sys, itertools, networkx as nx
for line in sys.stdin:
    g6=line.split()[0]
    G=nx.from_graph6_bytes(g6.encode()); n=G.number_of_nodes()
    N=[list(G[v]) for v in range(n)]
    c=0
    for p in itertools.permutations(range(1,n+1)):
        s={sum(p[u] for u in N[v]) for v in range(n)}
        c+= len(s)==n
    print(g6,c)
