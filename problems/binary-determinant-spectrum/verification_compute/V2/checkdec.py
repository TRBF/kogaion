"""Verify decomp output: every DECOMP witness R satisfies R R^T == G exactly (G from the input file).
usage: python checkdec.py n inputfile decompoutput"""
import sys
n = int(sys.argv[1])
inp = [l for l in open(sys.argv[2]) if '|' in l]
res = open(sys.argv[3]).read().split('\n')
stat = {}
i = 0
while i < len(res):
    l = res[i].split()
    if len(l) == 4 and l[2] in ('DECOMP', 'NONE', 'ABORT'):
        ln, v, st = int(l[0]), int(l[1]), l[2]
        stat[st] = stat.get(st, 0) + 1
        if st == 'DECOMP':
            rows = res[i + 1].split()[1:]
            R = [[1 if ch == '+' else -1 for ch in r] for r in rows]
            up = list(map(int, inp[ln - 1].split('|')[1].split()))
            G = [[n] * n for _ in range(n)]
            k = 0
            for a in range(n):
                for b in range(a + 1, n):
                    G[a][b] = G[b][a] = up[k]; k += 1
            for a in range(n):
                for b in range(n):
                    assert sum(R[a][c] * R[b][c] for c in range(n)) == G[a][b], (ln, a, b)
            i += 2; continue
    i += 1
print(stat, 'all DECOMP witnesses verified')
