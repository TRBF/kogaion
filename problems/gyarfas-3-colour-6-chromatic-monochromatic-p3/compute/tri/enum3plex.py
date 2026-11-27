"""Enumerate 3-regular 3-partite 3-uniform hypergraphs H with parts R,C,S of size m (hyperedges (r,c,s)),
up to isomorphism; output G = union of the three triangle factors (vertices = hyperedges of H, adjacent iff they
share a part-vertex) as graph6.
  --linear : H linear (two hyperedges share <=1 vertex)  <=> the three factors are pairwise edge-disjoint.
  default  : general (multi-hyperedges allowed) <=> factors arbitrary (union may lose edges).
Generation: row by row; partial structures deduped up to (row perms x col perms x sym perms) via pynauty
canonical certificate; final structures deduped up to full hypergraph isomorphism (also axis permutations).
usage: python enum3plex.py m [--linear] > out.g6"""
import sys, itertools
from pynauty import Graph, certificate

def cert_partial(rows, m, full=False):
    # rows: list of tuples of hyperedges (c,s); vertices: rows k, cols m, syms m, hyperedge nodes
    k = len(rows); E = [(r,c,s) for r,row in enumerate(rows) for (c,s) in row]
    N = k + 2*m + len(E)
    adj = {i:[] for i in range(N)}
    for i,(r,c,s) in enumerate(E):
        h = k+2*m+i
        adj[h] = [r, k+c, k+m+s]
    if full:
        col = [set(range(k+2*m)), set(range(k+2*m,N))]
    else:
        col = [set(range(k)), set(range(k,k+m)), set(range(k+m,k+2*m)), set(range(k+2*m,N))]
    g = Graph(N, directed=False, adjacency_dict=adj, vertex_coloring=col)
    return certificate(g)

def row_options(m, linear):
    opts = []
    if linear:
        for cs in itertools.combinations(range(m),3):
            for ss in itertools.permutations(range(m),3):
                if ss[0] < ss[1] < ss[2] or True:
                    opts.append(tuple(sorted(zip(cs,ss))))
        opts = sorted(set(opts))
    else:
        cells = [(c,s) for c in range(m) for s in range(m)]
        opts = list(itertools.combinations_with_replacement(cells,3))
    return opts

def ok_add(state, row, m, linear):
    cdeg, sdeg, pairs = state
    cd = list(cdeg); sd = list(sdeg)
    for (c,s) in row:
        cd[c]+=1; sd[s]+=1
        if cd[c]>3 or sd[s]>3: return None
        if linear and (c,s) in pairs: return None
    np_ = pairs | set(row) if linear else pairs
    return (tuple(cd), tuple(sd), np_)

def main():
    m = int(sys.argv[1]); linear = '--linear' in sys.argv
    opts = row_options(m, linear)
    level = {cert_partial([], m): ([], ((0,)*m,(0,)*m, frozenset()))}
    for k in range(m):
        new = {}
        rem = m-k-1
        for rows, st in level.values():
            for row in opts:
                st2 = ok_add(st, row, m, linear)
                if st2 is None: continue
                # feasibility: remaining rows must be able to fill degrees: each col needs 3-deg <= rem
                cap = rem if linear else 3*rem
                if any(3-d > cap for d in st2[0]) or any(3-d > cap for d in st2[1]): continue
                rows2 = rows+[row]
                c = cert_partial(rows2, m)
                if c not in new: new[c] = (rows2, (st2[0],st2[1],frozenset(st2[2])))
        level = new
        print(f'level {k+1}: {len(level)} partial classes', file=sys.stderr)
    final = {}
    for rows, st in level.values():
        c = cert_partial(rows, m, full=True)
        if c not in final: final[c] = rows
    print(f'm={m} linear={linear}: {len(final)} hypergraphs up to iso', file=sys.stderr)
    import networkx as nx
    for rows in final.values():
        E = [(r,c,s) for r,row in enumerate(rows) for (c,s) in row]
        g = nx.Graph(); g.add_nodes_from(range(len(E)))
        for i,j in itertools.combinations(range(len(E)),2):
            if any(E[i][t]==E[j][t] for t in range(3)): g.add_edge(i,j)
        sys.stdout.write(nx.to_graph6_bytes(g, header=False).decode())

main()
