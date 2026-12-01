"""Fast invariant comparison: (v, a, tr G^2..tr G^8) classes of candidate files.
usage: inv2.py 'globA' 'globB'   (PR-format lines "v g12 g13 g23 ..." or V2 ".nc" lines "v a tr2..tr8 | ...")"""
import sys, glob
import numpy as np
n = 12
iu = np.triu_indices(n, 1)

ROW = len(sys.argv) > 3 and sys.argv[3] == 'row'   # row-major upper triangle (myenum) instead of column-major (PR)

def load(files):
    S = set()
    for fn in files:
        rows = []
        for line in open(fn):
            if line.startswith('#') or not line.strip():
                continue
            if '|' in line:
                p = list(map(int, line.split('|')[0].split())); S.add(tuple(p[:9])); continue
            rows.append(list(map(int, line.split())))
        if not rows:
            continue
        A = np.array(rows, dtype=np.int64)
        for s in range(0, len(A), 50000):
            B = A[s:s + 50000]
            m = len(B)
            G = np.zeros((m, n, n), dtype=np.int64)
            # PR order: column by column, G12; G13 G23; G14 G24 G34; ...
            k = 1
            pairs = [(i, j) for i in range(n) for j in range(i + 1, n)] if ROW else [(i, j) for j in range(1, n) for i in range(j)]
            for i, j in pairs:
                G[:, i, j] = B[:, k]; G[:, j, i] = B[:, k]; k += 1
            G[:, np.arange(n), np.arange(n)] = n
            E = (G[:, 0, :] % 4 == 0).sum(axis=1)
            a = np.minimum(E, n - E)
            P = G.copy(); tr = []
            for _ in range(2, 9):
                P = np.matmul(P, G); tr.append(np.trace(P, axis1=1, axis2=2))
            for idx in range(m):
                S.add((int(B[idx, 0]), int(a[idx])) + tuple(int(t[idx]) for t in tr))
    return S

ROW_SAVE = ROW; ROW = False; A = load(sorted(glob.glob(sys.argv[1]))); ROW = ROW_SAVE; B = load(sorted(glob.glob(sys.argv[2])))
va = {x[0] for x in A}; vb = {x[0] for x in B}
print(sys.argv[1], "classes", len(A), "values", len(va), "|", sys.argv[2], "classes", len(B), "values", len(vb))
print("A-B classes", len(A - B), "B-A classes", len(B - A), "values A-B", sorted(va - vb), "values B-A", sorted(vb - va))
for x in sorted(B - A)[:10]:
    print("  only in B:", x)
