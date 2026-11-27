import networkx as nx
from kempe import build, confl, colourings
# Z5: K4 on {1,2,3,4} with edge 12 subdivided by s=0; two copies joined by bridge s-s'
E=[(0,1),(0,2),(1,3),(1,4),(2,3),(2,4),(3,4)]
E2=E+[(a+5,b+5) for a,b in E]+[(0,5)]
vid,TE,tag=build(E2)
C=confl(TE,len(vid))
cols=colourings(TE,C,1,0)
print("T(Z5-Z5) strongly 6-colourable:",bool(cols))
if cols:
    col=cols[0]
    ok=all(col[a]!=col[b] for a in range(len(TE)) for b in C[a])
    print("verified:",ok)
