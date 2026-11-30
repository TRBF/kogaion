"""For each graph in a .g6 file: defect = min number of edges that must be deleted so that the rest splits
into 3 P3-free classes (MaxSAT, RC2). A counterexample would have defect 0.
usage: python defect.py file.g6 nproc -> histogram of defects; graphs attaining the min saved to file.mindefect.g6"""
import sys, itertools, collections
from multiprocessing import Pool
from decomp2 import parse_g6

def defect(line):
    from pysat.formula import WCNF
    from pysat.examples.rc2 import RC2
    n, E = parse_g6(line)
    idx = {}
    for k, (u, v) in enumerate(E): idx[(u, v)] = k; idx[(v, u)] = k
    N = [[] for _ in range(n)]
    for u, v in E: N[u].append(v); N[v].append(u)
    X = lambda k, c: 3*k + c + 1
    w = WCNF()
    for k in range(len(E)):
        for a, b in ((0, 1), (0, 2), (1, 2)): w.append([-X(k, a), -X(k, b)])
        w.append([X(k, 0), X(k, 1), X(k, 2)], weight=1)
    for (b, c) in E:
        for a in N[b]:
            if a == c: continue
            for d in N[c]:
                if d in (a, b): continue
                for col in range(3):
                    w.append([-X(idx[(a, b)], col), -X(idx[(b, c)], col), -X(idx[(c, d)], col)])
    with RC2(w) as r:
        r.compute(); return line.strip(), r.cost, len(E)

if __name__ == '__main__':
    fn = sys.argv[1]; P = int(sys.argv[2])
    lines = [l for l in open(fn) if l.strip()]
    hist = collections.Counter(); best = None; arg = []
    with Pool(P) as pool:
        for g6, c, m in pool.imap_unordered(defect, lines, chunksize=64):
            hist[c] += 1
            if best is None or c < best: best = c; arg = [g6]
            elif c == best: arg.append(g6)
    print(fn, 'graphs', len(lines), 'defect histogram', dict(sorted(hist.items())), 'min', best, flush=True)
    open(fn + '.mindefect.g6', 'w').write('\n'.join(arg) + '\n')
