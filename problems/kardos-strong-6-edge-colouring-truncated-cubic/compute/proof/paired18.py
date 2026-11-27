import sys, networkx as nx
from paired import edge_colourings, solve_paired, check_strong
fn=sys.argv[1]; r=int(sys.argv[2]); mod=int(sys.argv[3])
ok=c2=fail=0
for li,line in enumerate(open(fn)):
    if li%mod!=r: continue
    G=nx.from_graph6_bytes(line.strip().encode())
    E,inc,cols=edge_colourings(G,limit=1)
    if not cols: c2+=1; continue
    res=solve_paired(G,E,inc,cols[0])
    if res and check_strong(G,E,inc,cols[0],*res): ok+=1
    else:
        E,inc,cols=edge_colourings(G)
        good=any(solve_paired(G,E,inc,t) for t in cols)
        print("FIRST TAU FAILED",line.strip(),"some tau works:",good,flush=True)
        if good: ok+=1
        else: fail+=1
print("chunk",r,"of",mod,"class1 ok",ok,"class2(or bridged)",c2,"fail",fail)
