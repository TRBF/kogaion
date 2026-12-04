"""Solver C scratch: test the one-step Kempe sufficient condition for 3-support Z2^2 boundaries.

For a pair {x,y} and a Z2^2-colouring f0 (values 1,2,3) with boundary c(1_x+1_y) (c=1 fixed; by the
Aut(Z2^2)-symmetry this loses nothing), and d in {2,3}, let K_d(f0) be the component of
H_d(f0) = {e : f0(e) != d} containing x (it also contains y: x,y are its only odd-degree vertices).
Criterion KEMPE(x,y;z): some f0 and d with z in K_d(f0).  Then every b supported on {x,y,z} is admissible
(Lemma 5 in the write-up).  We test: for every triple, some ordering (pair, third) satisfies KEMPE.
Also records triples for which NO ordering works (then the triple needs a different argument).
Usage: python kempe3.py results.jsonl [maxn]
"""
import sys, json, itertools
import networkx as nx


def all_colourings(G, x, y, c=1, limit=None):
    E = list(G.edges())
    inc = {v: [] for v in G}
    for i, (a, b) in enumerate(E):
        inc[a].append(i); inc[b].append(i)
    order = [ (E.index(e) if e in E else E.index((e[1], e[0]))) for e in nx.edge_bfs(G, x)]
    col = [0] * len(E)
    out = []

    def vertex_ok(v):
        vals = [col[j] for j in inc[v]]
        if 0 in vals:
            # partial check
            vs = [t for t in vals if t]
            if v in (x, y):
                # final pattern {q,q,c}: sum (xor) = c ; partial: at most... allow anything consistent
                if len(vs) == 2:
                    a, b = vs
                    # third value t must be nonzero with a^b^t == c
                    t = a ^ b ^ c
                    return t != 0
                return True
            return len(set(vs)) == len(vs)
        s = vals[0] ^ vals[1] ^ vals[2]
        return s == (c if v in (x, y) else 0)

    def rec(p):
        if limit and len(out) >= limit:
            return
        if p == len(order):
            out.append(col[:])
            return
        i = order[p]
        a, b = E[i]
        for k in (1, 2, 3):
            col[i] = k
            if vertex_ok(a) and vertex_ok(b):
                rec(p + 1)
        col[i] = 0
    rec(0)
    return E, out


def main():
    path = sys.argv[1]
    for line in open(path):
        r = json.loads(line)
        if not r.get('bicritical'):
            continue
        G = nx.convert_node_labels_to_integers(nx.from_graph6_bytes(r['g6'].encode()))
        n = G.number_of_nodes()
        cover = {}  # (x,y) -> set of z reached
        for x, y in itertools.combinations(range(n), 2):
            E, cols = all_colourings(G, x, y)
            reach = set()
            for f in cols:
                for d in (2, 3):
                    H = nx.Graph()
                    H.add_nodes_from(range(n))
                    H.add_edges_from(e for e, v in zip(E, f) if v != d)
                    reach |= nx.node_connected_component(H, x)
            cover[(x, y)] = reach
        bad = []
        for x, y, z in itertools.combinations(range(n), 3):
            ok = (z in cover[(x, y)]) or (y in cover[(x, z)]) or (x in cover[(y, z)])
            if not ok:
                bad.append((x, y, z))
        never = sum(1 for k in cover if len(cover[k]) < n)
        print(json.dumps({'g6': r['g6'], 'n': n, 'triples_failing_kempe': len(bad),
                          'pairs_not_covering_all': never,
                          'min_cover': min(len(v) for v in cover.values())}), flush=True)


if __name__ == '__main__':
    main()
