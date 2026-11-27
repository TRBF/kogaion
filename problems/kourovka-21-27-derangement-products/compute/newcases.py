#!/usr/bin/env python3
"""List phase-1 (G,H) pairs with rank>=2 Lie-type G NOT covered by Burness-Fusari 2025:
   H insoluble (Thm D(ii)), delta <= 1/2 (Lemma 3.22), and for G = L_n(q), H = P_1 or P_{n-1} only (Thm E)."""
import re
from fractions import Fraction
sol = {}
for line in open('out/solubility_phase1.txt'):
    g, h, s = [x.strip() for x in line.split('|')]
    sol.setdefault(g, []).append(s.endswith('true'))
lie2 = list(sol)
cur = None; idx = {}
rows = []
for f in ['out/b1.txt', 'out/b2.txt', 'out/b3.txt', 'out/b4.txt']:
    for line in open(f):
        if line.startswith('GROUP'):
            cur = line.split()[1]; idx[cur] = 0
        elif line.startswith('  MAX') and cur in sol:
            m = re.match(r'  MAX (.*?) index=(\d+) delta=(\S+) .*VERDICT=(\w+) hardest=(\S+) ratio=(\S+) pair1CD=(\S+)', line)
            soluble = sol[cur][idx[cur]]; idx[cur] += 1
            d = Fraction(m[3])
            isL = cur.startswith('L')
            if isL:
                n = int(re.match(r'L(\d+)', cur)[1])
                q = int(re.match(r'L\d+\((\d+)\)', cur)[1])
                # P1/P_{n-1}: index (q^n-1)/(q-1)
                covered = int(m[2]) != (q**n - 1)//(q - 1)
            else:
                covered = False
            covered = covered or soluble or d > Fraction(1, 2)
            rows.append((cur, m[1], int(m[2]), d, soluble, covered, m[4], m[6], m[7]))
print('| G | H | index | delta | H soluble | covered by BF | G=Delta^2 | min ratio | {1}uCD |')
print('|---|---|---|---|---|---|---|---|---|')
for r in rows:
    if not r[5]:
        print(f'| {r[0]} | {r[1]} | {r[2]} | {float(r[3]):.4f} | {r[4]} | {r[5]} | {r[6]} | {float(r[7]):.3f} | {r[8]} |')
print(f'\n{sum(1 for r in rows if not r[5])} of {len(rows)} phase-1 rank>=2 (G,H) pairs were not covered by BF results; all have verdict', set(r[6] for r in rows))
