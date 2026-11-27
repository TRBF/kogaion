import networkx as nx
def circ(n,S):
    G=nx.Graph(); G.add_nodes_from(range(n))
    for i in range(n):
        for s in S: G.add_edge(i,(i+s)%n)
    return G
def g6(G): return nx.to_graph6_bytes(nx.convert_node_labels_to_integers(G),header=False).decode().strip()
