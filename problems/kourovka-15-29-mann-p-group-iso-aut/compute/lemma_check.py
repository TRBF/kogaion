#!/usr/bin/env python3
"""Check Lemma: if G has order p^n, rank d, exponent-p class (p-class) 2, then |Aut(G)| >= p^{d(n-d)}.
Uses full AutPGrp data for orders 128, 256 and p-class-2 id lists from pclass2ids.g."""
import glob, math
for N, n in [(128, 7), (256, 8)]:
    rows = {int(l.split()[0]): l.split() for f in glob.glob(f"out/{N}_full_*.done") for l in open(f)}
    ids = [int(x) for x in open(f"pclass2_{N}.txt")]
    bad = 0; tight = 0
    for i in ids:
        d = int(rows[i][3]); s = int(rows[i][6])
        if s < 2 ** (d * (n - d)): bad += 1; print("VIOLATION", N, i, d, s)
        if s == 2 ** (d * (n - d)): tight += 1
    print(N, "p-class-2 groups:", len(ids), "violations:", bad, "tight:", tight,
          "min |Aut|/|G| among rank 2..n-2:", min(int(rows[i][6]) / N for i in ids if 2 <= int(rows[i][3]) <= n - 2))
