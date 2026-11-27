"""Independent check for Conjecture 3.2 bookkeeping: for every tree line in trees/*.txt.xz,
twin-free (as certified/declared by dal) <=> every support vertex has exactly one leaf neighbour.
Also counts trees per n and compares with OEIS A000055."""
import sys, lzma, glob, networkx as nx, collections, re
A000055=[1,1,1,1,2,3,6,11,23,47,106,235,551,1301,3159,7741,19320,48629,123867,317955,823065,2144505,5623756,14828074]
cnt=collections.Counter(); tf=collections.Counter(); bad=0
for fn in sorted(glob.glob('trees/*.txt.xz')):
    for line in lzma.open(fn,'rt'):
        g6,tag=line.split()[:2]
        G=nx.from_graph6_bytes(g6.encode()); n=G.number_of_nodes()
        assert nx.is_tree(G)
        cnt[n]+=1
        if n<=2: cond=True
        else:
            leaves=[v for v in G if G.degree(v)==1]
            sup=collections.Counter(next(iter(G[v])) for v in leaves)
            cond=all(c==1 for c in sup.values())
        declared_tf = tag!='T'
        if declared_tf: tf[n]+=1
        if cond!=declared_tf: bad+=1; print('MISMATCH',line.strip())
for n in sorted(cnt): print(n, 'trees',cnt[n],'A000055',A000055[n],'ok' if cnt[n]==A000055[n] else 'COUNT MISMATCH','twinfree(=1 leaf per support)',tf[n])
print('mismatches',bad)
