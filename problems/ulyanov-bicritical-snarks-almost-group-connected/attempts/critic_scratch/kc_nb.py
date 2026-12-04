import sys
sys.argv=['x']
src=open('kc_test.py').read().split("if __name__")[0]
exec(src)
import networkx as nx
for n in (20,22,24,26):
    lines=[l.strip() for l in open(f'../../compute/data_hog/Generated_graphs.{n}.05.sn.cyc4.g6','rb') if l.strip()]
    tot_g=0; viol_g=0; viol_pairs=0
    for i,l in enumerate(lines[:60]):
        G=nx.convert_node_labels_to_integers(nx.from_graph6_bytes(l))
        bad,mc=run(G)
        v=[bp for bp in bad if bp[2]>0]  # colourable pair with incomplete cover
        tot_g+=1; viol_g+= bool(v); viol_pairs+=len(v)
        if v and viol_g<=3: print('KC violation n',n,'graph',i,v[:3],flush=True)
    print('n',n,'graphs',tot_g,'graphs with KC violation on a colourable pair',viol_g,'pairs',viol_pairs,flush=True)
