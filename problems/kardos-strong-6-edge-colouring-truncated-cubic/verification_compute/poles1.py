import sys, networkx as nx
from multiprocessing import Pool
from tcore import *
def z5(off):  # K4 on off+1..off+4 with edge (off+1,off+2) subdivided by off+0 ; pole off+0
    a,b,c,d,x=off+1,off+2,off+3,off+4,off
    return [(x,a),(x,b),(a,c),(a,d),(b,c),(b,d),(c,d)], x
def test(line):
    G=nx.from_graph6_bytes(line.strip().encode())
    n=G.number_of_nodes()
    p=[v for v in G if G.degree(v)==2]; assert len(p)==1
    ez,x=z5(n)
    edges=list(G.edges())+ez+[(p[0],x)]
    E,_=truncate(edges,n+5)
    C=conflict_graph(E)
    col=colour(C)
    return col is not None and check(C,col)
if __name__=='__main__':
    lines=open(sys.argv[1]).read().split()
    with Pool(4) as P: r=P.map(test,lines,chunksize=8)
    print(sys.argv[1],len(r),"good",sum(r),"bad",len(r)-sum(r))
