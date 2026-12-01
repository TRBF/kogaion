"""Reorder the vertices of each Gram line by a fixed permutation (default: reversed) -> new input for decomp."""
import sys
n = int(sys.argv[1]); mode = sys.argv[2] if len(sys.argv) > 2 else 'rev'
for line in sys.stdin:
    if '|' not in line: continue
    head, tail = line.split('|')
    up = list(map(int, tail.split()))
    G = [[n] * n for _ in range(n)]; k = 0
    for a in range(n):
        for b in range(a + 1, n): G[a][b] = G[b][a] = up[k]; k += 1
    if mode == 'rev': p = list(range(n))[::-1]
    else:  # sort vertices by number of zero entries in their row (most constrained-looking first)
        p = sorted(range(n), key=lambda i: sum(1 for j in range(n) if G[i][j] == 0))
    print(head + '|', ' '.join(str(G[p[a]][p[b]]) for a in range(n) for b in range(a + 1, n)))
