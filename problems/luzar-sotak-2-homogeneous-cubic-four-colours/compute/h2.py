#!/usr/bin/env python3
"""Compute h(G) = min #colours in a 2-homogeneous colouring (proper; every open
neighbourhood has exactly 2 distinct colours) for all connected cubic graphs on n vertices.

Usage: h2.py n [nworkers] [nparts]
Encoding: x[v][c] exactly-one; proper; for every v with N(v)={a,b,c}:
  not all equal: for each colour c: -(xa,c & xb,c & xc,c)
  not all distinct: OR over pairs p in {ab,ac,bc}, colours c of y[p,c], y[p,c] -> x.,c both ends.
"With k colours" means colours from {0..k-1} (<= k used), so SAT is monotone in k and
h(G) = least k with SAT. Existence of ANY 2-homog colouring is tested with k = n.
Symmetry breaking: vertex 0 gets colour 0, its first neighbour colour 1 (valid since adjacent).
"""
import sys, os, subprocess, json, time
from multiprocessing import Pool
import networkx as nx
from pysat.solvers import Cadical153

GENG = "/data/code/conjecturesgobrr/tools/nauty2_8_9/geng"

def parse_g6(s):
    G = nx.from_graph6_bytes(s.encode())
    n = G.number_of_nodes()
    return n, [sorted(G[v]) for v in range(n)], G

def cnf(n, adj, k):
    X = lambda v, c: v * k + c + 1
    nv = n * k
    cl = []
    for v in range(n):
        cl.append([X(v, c) for c in range(k)])
        for c in range(k):
            for d in range(c + 1, k):
                cl.append([-X(v, c), -X(v, d)])
    for v in range(n):
        for u in adj[v]:
            if u > v:
                for c in range(k):
                    cl.append([-X(u, c), -X(v, c)])
    for v in range(n):
        a, b, c3 = adj[v]
        for c in range(k):
            cl.append([-X(a, c), -X(b, c), -X(c3, c)])
        big = []
        for (p, q) in ((a, b), (a, c3), (b, c3)):
            if q in adj[p]:
                continue  # adjacent: can never be equal
            for c in range(k):
                nv += 1
                y = nv
                cl.append([-y, X(p, c)])
                cl.append([-y, X(q, c)])
                big.append(y)
        cl.append(big)  # empty clause if N(v) is a triangle -> UNSAT (correct: K4)
    cl.append([X(0, 0)])
    if k >= 2:
        cl.append([X(adj[0][0], 1)])
    return cl, X

def solve(n, adj, k, want_model=False):
    cl, X = cnf(n, adj, k)
    if any(len(c) == 0 for c in cl):
        return (False, None)
    with Cadical153(bootstrap_with=cl) as s:
        r = s.solve()
        if r and want_model:
            m = set(l for l in s.get_model() if l > 0)
            col = [next(c for c in range(k) if X(v, c) in m) for v in range(n)]
            return (True, col)
        return (r, None)

def check_colouring(adj, col):
    n = len(adj)
    for v in range(n):
        for u in adj[v]:
            if col[u] == col[v]:
                return False
        if len({col[u] for u in adj[v]}) != 2:
            return False
    return True

def analyse(g6):
    n, adj, G = parse_g6(g6)
    h = None
    cert = None
    for k in (3, 4):
        r, col = solve(n, adj, k, want_model=True)
        if r:
            assert check_colouring(adj, col)
            h = k; cert = col
            break
    if h is None:
        r, col = solve(n, adj, n, want_model=True)
        if not r:
            h = 'inf'
        else:
            assert check_colouring(adj, col)
            for k in range(5, n + 1):
                r, col = solve(n, adj, k, want_model=True)
                if r:
                    h = k; cert = col
                    break
    bridgeless = not nx.has_bridges(G)
    bip = nx.is_bipartite(G)
    tri = sum(nx.triangles(G).values()) // 3
    return h, bridgeless, bip, tri, cert

def work(args):
    n, res, mod = args
    ck = os.path.join(os.path.dirname(os.path.abspath(__file__)), f"parts_n{n}", f"{res}_{mod}.json")
    if os.path.exists(ck):
        with open(ck) as f:
            d = json.load(f)
        return d["counts"], d["special"]
    p = subprocess.Popen([GENG, "-cq", "-d3", "-D3", str(n), f"{res}/{mod}"], stdout=subprocess.PIPE, text=True)
    counts = {}
    special = []
    for line in p.stdout:
        g6 = line.strip()
        if not g6:
            continue
        h, br, bip, tri, cert = analyse(g6)
        key = f"{h}|{int(br)}|{int(bip)}|{int(tri>0)}"
        counts[key] = counts.get(key, 0) + 1
        if h == 'inf' or (h != 'inf' and h >= 5):
            special.append({"g6": g6, "h": h, "bridgeless": br, "bipartite": bip, "triangles": tri, "cert": cert})
    p.wait()
    os.makedirs(os.path.dirname(ck), exist_ok=True)
    with open(ck + ".tmp", "w") as f:
        json.dump({"counts": counts, "special": special}, f)
    os.replace(ck + ".tmp", ck)  # checkpoint: reruns skip finished parts
    return counts, special

if __name__ == "__main__":
    n = int(sys.argv[1]); nw = int(sys.argv[2]) if len(sys.argv) > 2 else 12
    mod = int(sys.argv[3]) if len(sys.argv) > 3 else max(nw * 8, 1)
    t = time.time()
    tot = {}; specials = []
    with Pool(nw) as pool:
        for c, s in pool.imap_unordered(work, [(n, r, mod) for r in range(mod)]):
            for k, v in c.items():
                tot[k] = tot.get(k, 0) + v
            specials += s
    out = {"n": n, "counts": tot, "special": specials, "seconds": time.time() - t}
    d = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(d, f"results_n{n}.json"), "w") as f:
        json.dump(out, f, indent=1)
    print(n, sum(tot.values()), "graphs", f"{out['seconds']:.1f}s", "special:", len(specials),
          "h>=5:", sum(1 for s in specials if s['h'] != 'inf'))
