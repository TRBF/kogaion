"""Structure of sub-threshold (delta=(n-1)/2, odd n) diameter-2 graphs with rc>=3."""
import networkx as nx, sys
for f in sys.argv[1:]:
  for l in open(f):
    G=nx.from_graph6_bytes(l.strip().encode()); n=G.number_of_nodes()
    v=max(G, key=G.degree); H=G.copy(); H.remove_node(v)
    Hc=nx.complement(G)
    print(f.split('/')[-1], l.strip(), 'degs', sorted(d for _,d in G.degree()), '| complement degs', sorted(d for _,d in Hc.degree()),
          '| complement components', sorted(len(c) for c in nx.connected_components(Hc)),
          '| complement cycles?', all(d==2 for _,d in Hc.degree()),
          '| G-v nb of v:', G.degree(v), 'G-v degs', sorted(d for _,d in H.degree()))
