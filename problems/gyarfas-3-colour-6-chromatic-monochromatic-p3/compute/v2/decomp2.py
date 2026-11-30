"""v2 decomposition test: does E(G) split into 3 classes, each P3-free (P3 = path with 3 edges)?
Encoding: x[e][c] exactly-one; for every edge e=bc and every a in N(b)-{c}, d in N(c)-{b}, a!=d:
not(x[ab][c] & x[bc][c] & x[cd][c]).  Colour symmetry: first edge gets colour 0.
Also counts the number of decompositions is NOT attempted; we only need existence.
usage: python decomp2.py file.g6 [nproc]  -> prints counts; decomposable graphs (with certificate) -> file.decomp.json"""
import sys, json, itertools
from multiprocessing import Pool

def parse_g6(s):
    s = s.strip(); n = ord(s[0]) - 63; bits = []
    for ch in s[1:]:
        x = ord(ch) - 63; bits += [(x >> (5 - k)) & 1 for k in range(6)]
    E = []; t = 0
    for j in range(1, n):
        for i in range(j):
            if bits[t]: E.append((i, j))
            t += 1
    return n, E

def decompose(n, E):
    from pysat.solvers import Solver
    idx = {}
    for k, (u, v) in enumerate(E): idx[(u, v)] = k; idx[(v, u)] = k
    N = [[] for _ in range(n)]
    for u, v in E: N[u].append(v); N[v].append(u)
    X = lambda k, c: 3 * k + c + 1
    cls = []
    for k in range(len(E)):
        cls.append([X(k, 0), X(k, 1), X(k, 2)])
        cls += [[-X(k, a), -X(k, b)] for a, b in ((0, 1), (0, 2), (1, 2))]
    for (b, c) in E:
        for a in N[b]:
            if a == c: continue
            for d in N[c]:
                if d == b or d == a: continue
                for col in range(3):
                    cls.append([-X(idx[(a, b)], col), -X(idx[(b, c)], col), -X(idx[(c, d)], col)])
    if E: cls.append([X(0, 0)])
    with Solver(name='cd15', bootstrap_with=cls) as S:
        if not S.solve(): return None
        m = set(l for l in S.get_model() if l > 0)
    return [[list(E[k]) for k in range(len(E)) if X(k, c) in m] for c in range(3)]

def work(line):
    n, E = parse_g6(line)
    r = decompose(n, E)
    return (line.strip(), r)

if __name__ == '__main__':
    fn = sys.argv[1]; npr = int(sys.argv[2]) if len(sys.argv) > 2 else 4
    lines = [l for l in open(fn) if l.strip()]
    found = []
    with Pool(npr) as P:
        for g6, r in P.imap_unordered(work, lines, chunksize=256):
            if r is not None: found.append({'g6': g6, 'classes': r})
    print(fn, 'graphs', len(lines), 'decomposable', len(found), flush=True)
    if found: json.dump(found, open(fn + '.decomp.json', 'w'))
