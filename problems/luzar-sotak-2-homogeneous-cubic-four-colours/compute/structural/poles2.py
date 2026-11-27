"""2-poles: connected graphs with exactly two vertices of degree 2 (ports p1,p2), rest degree 3.
Add external vertices e1~p1, e2~p2 (no nbhd condition at e1,e2). Compute realisable interface
patterns (equality pattern of colours of p1,p2,e1,e2) with unbounded palette (Real) and with a
4-palette (Real4).  Patterns: D, PP(p1=p2), EE(e1=e2), X1(p1=e2), X2(p2=e1), CL(p1=e2,p2=e1), PE(p1=p2,e1=e2)."""
import sys, json
from common import *
PATS = {  # name: (equal pairs, unequal pairs) over indices 0=p1,1=p2,2=e1,3=e2
 'D': ([], [(0,1),(2,3),(0,3),(1,2)]),
 'PP': ([(0,1)], [(2,3),(0,3),(1,2)]),
 'EE': ([(2,3)], [(0,1),(0,3),(1,2)]),
 'X1': ([(0,3)], [(0,1),(2,3),(1,2)]),
 'X2': ([(1,2)], [(0,1),(2,3),(0,3)]),
 'CL': ([(0,3),(1,2)], [(0,1)]),
 'PE': ([(0,1),(2,3)], [(0,3)]),
}
SWAP = {'D':'D','PP':'EE','EE':'PP','X1':'X2','X2':'X1','CL':'CL','PE':'PE'}

def pole_patterns(adj, ports, k=None):
    m = len(adj)
    p1, p2 = ports
    A = [list(a) for a in adj] + [[p1], [p2]]
    e1, e2 = m, m + 1
    A[p1] = A[p1] + [e1]; A[p2] = A[p2] + [e2]
    A = [sorted(a) for a in A]
    K = k if k is not None else m + 2
    out = {}
    for name, (eqs, neqs) in PATS.items():
        e = homog_enc(A, K, constrained=list(range(m)))
        idx = [p1, p2, e1, e2]
        for (i, j) in eqs: e.eq(idx[i], idx[j])
        for (i, j) in neqs: e.neq(idx[i], idx[j])
        col = e.solve()
        if col is not None:
            assert check(A, col, constrained=range(m))
            out[name] = col
    return out

if __name__ == "__main__":
    mmax = int(sys.argv[1])
    results = []
    for m in range(4, mmax + 1, 2):
        e = (3 * m - 2) // 2
        for g in geng(m, ["-d2", "-D3"], [f"{e}:{e}"]):
            adj = g6_to_adj(g)
            ports = [v for v in range(m) if len(adj[v]) == 2]
            if len(ports) != 2: continue
            R = pole_patterns(adj, ports)
            R4 = pole_patterns(adj, ports, 4)
            results.append({'g6': g, 'm': m, 'ports': ports, 'adjacent_ports': ports[1] in adj[ports[0]],
                            'Real': sorted(R), 'Real4': sorted(R4)})
            print(m, g, ports, sorted(R), "R4!=R" if sorted(R) != sorted(R4) else "", flush=True)
    json.dump(results, open(f"poles2_upto{mmax}.json", "w"), indent=0)
