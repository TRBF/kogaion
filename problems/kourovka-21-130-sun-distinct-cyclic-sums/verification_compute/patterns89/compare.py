"""Compare verifier's orbit list with the author's orbits file.
usage: python compare.py n theirs.orbits.txt(.xz) mine_n.txt nproc"""
import sys, lzma
from multiprocessing import Pool
from common import Ctx
n = int(sys.argv[1]); C = Ctx(n)

def parse(line):
    p = line.split()
    m = 0
    for t in p[4:]:
        a, b, c, d = map(int, t)
        m |= 1 << C.key(a, b, c, d)
    return m, int(p[1]), int(p[2]), int(p[3])

def proc(line):
    m, aut, ng, mx = parse(line)
    cl = C.closure(m)
    return (C.canon(m), m, aut, ng, mx, C.aut(m), cl == m)

if __name__ == '__main__':
    fn = sys.argv[2]
    f = lzma.open(fn, 'rt') if fn.endswith('.xz') else open(fn)
    lines = [l for l in f.read().splitlines() if not l.startswith('#')]
    mine = {}
    for l in open(sys.argv[3]):
        h, a, mx = l.split(); mine[int(h, 16)] = (int(a), int(mx))
    with Pool(int(sys.argv[4])) as pool:
        res = pool.map(proc, lines, chunksize=256)
    keys = [r[0] for r in res]
    print(f"theirs: {len(lines)} lines, distinct canon {len(set(keys))}; mine: {len(mine)}")
    print("same orbit set:", set(keys) == set(mine))
    print("their reps closed&consistent (my closure == rep):", all(r[6] for r in res))
    print("their |Aut| == my |Aut| on their rep:", all(r[2] == r[5] for r in res))
    print("their |Aut| == my |Aut| of my orbit:", all(r[2] == mine[r[0]][0] for r in res if r[0] in mine))
    print("maximal flags agree:", all(r[4] == mine[r[0]][1] for r in res if r[0] in mine))
    with open(f"theirs_n{n}_labelled.txt", 'w') as g:
        for r in res: g.write(f"{r[1]:x} {r[3]}\n")
