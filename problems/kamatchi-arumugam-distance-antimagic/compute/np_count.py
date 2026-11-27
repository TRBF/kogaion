"""Second independent exact counter (numpy): enumerates ALL n! labellings (n<=10) as a matrix,
computes open-neighbourhood sums W = P @ A, counts rows with pairwise distinct entries.
usage: python np_count.py < file_with_g6_in_first_column   -> prints g6 count n! fraction"""
import sys, itertools, math, numpy as np, networkx as nx
cache={}
def perms(n):
    if n not in cache: cache[n]=np.array(list(itertools.permutations(range(1,n+1))),dtype=np.int16)
    return cache[n]
for line in sys.stdin:
    g6=line.split()[0]
    G=nx.from_graph6_bytes(g6.encode()); n=G.number_of_nodes()
    A=nx.to_numpy_array(G,nodelist=range(n),dtype=np.int16)
    P=perms(n); tot=0
    for s in range(0,len(P),400000):
        W=P[s:s+400000]@A           # W[r,v] = sum of labels of neighbours of v
        W.sort(axis=1)
        tot+=int(np.all(W[:,1:]!=W[:,:-1],axis=1).sum())
    print(g6,tot,math.factorial(n),tot/math.factorial(n),flush=True)
