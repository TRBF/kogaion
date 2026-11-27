#!/usr/bin/env python3
"""Structural analysis of cubic graphs with no 2-homogeneous colouring (h = inf).
For each bridge, each side H has a root r of degree 2 in H. Call a side BAD if there is no
proper colouring of H in which every degree-3 vertex of H sees exactly 2 colours and r's two
H-neighbours are coloured (any colours; r's own constraint involves the outside vertex and is
dropped - this is a relaxation, so BAD sides force h=inf). We record minimal BAD sides up to iso.
Also: Petersen h, and the set of 'explained' inf graphs."""
import json, sys, itertools
import networkx as nx
from pysat.solvers import Cadical153

def side_ok(H, k):
    n = H.number_of_nodes(); nodes = list(H.nodes()); idx = {v: i for i, v in enumerate(nodes)}
    X = lambda v, c: idx[v] * k + c + 1
    nv = n * k; cl = []
    for v in nodes:
        cl.append([X(v, c) for c in range(k)])
        for c in range(k):
            for d in range(c + 1, k): cl.append([-X(v, c), -X(v, d)])
    for u, v in H.edges():
        for c in range(k): cl.append([-X(u, c), -X(v, c)])
    for v in nodes:
        N = list(H[v])
        if len(N) != 3: continue
        a, b, c3 = N
        for c in range(k): cl.append([-X(a, c), -X(b, c), -X(c3, c)])
        big = []
        for p, q in ((a, b), (a, c3), (b, c3)):
            if H.has_edge(p, q): continue
            for c in range(k):
                nv += 1; cl += [[-nv, X(p, c)], [-nv, X(q, c)]]; big.append(nv)
        if not big: return False
        cl.append(big)
    with Cadical153(bootstrap_with=cl) as s:
        return s.solve()

def bad_sides(G):
    out = []
    for u, v in nx.bridges(G):
        H = G.copy(); H.remove_edge(u, v)
        for root in (u, v):
            S = H.subgraph(nx.node_connected_component(H, root)).copy()
            if not side_ok(S, S.number_of_nodes()):
                out.append(S)
    return out

if __name__ == "__main__":
    ns = [int(a) for a in sys.argv[1:]]
    gadgets = []  # list of (graph6 of side, size)
    report = {}
    for n in ns:
        d = json.load(open(f"results_n{n}.json"))
        infs = [s for s in d["special"] if s["h"] == "inf"]
        explained = 0; unexplained = []
        for s in infs:
            G = nx.from_graph6_bytes(s["g6"].encode())
            bs = bad_sides(G)
            if bs:
                explained += 1
                m = min(bs, key=lambda S: S.number_of_nodes())
                if not any(nx.is_isomorphic(m, g) for g, _ in gadgets):
                    gadgets.append((m, n))
            else:
                unexplained.append(s["g6"])
        report[n] = {"inf": len(infs), "explained_by_bad_bridge_side": explained,
                     "unexplained": unexplained}
        print(n, report[n]["inf"], explained, "unexplained:", unexplained)
    # minimal gadgets: keep those not containing a smaller gadget as a bridge-side? just list
    gl = []
    for g, n in sorted(gadgets, key=lambda t: t[0].number_of_nodes()):
        gl.append({"nodes": g.number_of_nodes(), "first_seen_n": n,
                   "edges": sorted(tuple(sorted(e)) for e in nx.convert_node_labels_to_integers(g).edges()),
                   "triangles": sum(nx.triangles(g).values()) // 3,
                   "has_bridge": nx.has_bridges(g)})
    print("distinct minimal bad sides:", len(gl))
    for x in gl:
        print(x["nodes"], x["first_seen_n"], "tri", x["triangles"], "bridge", x["has_bridge"], x["edges"])
    json.dump({"per_n": report, "gadgets": gl}, open("inf_analysis.json", "w"), indent=1)
