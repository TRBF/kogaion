"""Independent check for Conjecture 3.2 bookkeeping (networkx graph6 decoding; no code shared with dal.c).
For every line of trees/t<n>*.txt.xz with NMIN<=n<=NMAX:
  - the graph is a tree on n vertices;
  - declared twin-free (certificate line) <=> no two leaves share a neighbour (n>=3) [open-nbhd twins in a tree
    can only be two leaves on a common support vertex, or n<=2 cases];
  - certificate lines: labels are a permutation of 1..n with pairwise distinct open-neighbourhood sums.
Compares #trees with OEIS A000055 (only for n where twin lines were kept, n<=22) and #twin-free trees with
OEIS A002988 (offset 0; numerically equal to our twin-free-tree counts).
usage: python tree_leafcheck.py NMIN NMAX"""
import sys, lzma, glob, collections, networkx as nx
from multiprocessing import Pool
A000055=[1,1,1,1,2,3,6,11,23,47,106,235,551,1301,3159,7741,19320,48629,123867,317955,823065,2144505,5623756,14828074,39299897,104636890,279793450]
A002988=[1,1,1,0,1,1,2,3,6,10,21,39,82,167,360,766,1692,3726,8370,18866,43029,98581,227678,528196,1232541,2888142,6798293,16061348,38086682]
def work(fn):
    cnt=collections.Counter(); tf=collections.Counter(); bad=[]
    for line in lzma.open(fn,'rt'):
        p=line.split(); g6,tag=p[0],p[1]
        G=nx.from_graph6_bytes(g6.encode()); n=G.number_of_nodes()
        if not nx.is_tree(G): bad.append(('NOTTREE',line)); continue
        cnt[n]+=1
        if n<=2: cond=True
        else:
            sup=collections.Counter(next(iter(G[v])) for v in G if G.degree(v)==1)
            cond=all(c==1 for c in sup.values())
        declared_tf = tag!='T'
        if declared_tf:
            tf[n]+=1
            lab=[int(x) for x in tag.split(',')] if tag!='NONE' else None
            ok = lab is not None and sorted(lab)==list(range(1,n+1)) and \
                 len({sum(lab[u] for u in G[v]) for v in range(n)})==n
            if not ok: bad.append(('BADCERT',line))
        if cond!=declared_tf: bad.append(('MISMATCH',line))
    return cnt,tf,bad
if __name__=='__main__':
    a,b=int(sys.argv[1]),int(sys.argv[2])
    files=[f for n in range(a,b+1) for f in sorted(glob.glob(f'trees/t{n}.txt.xz')+glob.glob(f'trees/t{n}_*.txt.xz'))]
    cnt=collections.Counter(); tf=collections.Counter(); bad=[]
    with Pool(16) as P:
        for c,t,bd in P.imap_unordered(work,files): cnt+=c; tf+=t; bad+=bd
    for n in range(a,b+1):
        tot = 'trees %d A000055 %d %s'%(cnt[n],A000055[n],'ok' if cnt[n]==A000055[n] else 'MISMATCH') if n<=22 else 'twin lines not stored'
        print(n, tot, '| twinfree certified %d A002988 %d %s'%(tf[n],A002988[n],'ok' if tf[n]==A002988[n] else 'MISMATCH'))
    print('bad lines',len(bad)); [print(*x) for x in bad[:20]]
