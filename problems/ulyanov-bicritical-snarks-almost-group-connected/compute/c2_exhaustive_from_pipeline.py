"""Exhaustive (C2) verdicts read off the exact pipeline results.
(C2)(S) <=> b = 2*1_S admissible (Thm 1 with T = empty); the pipeline computes ALL non-admissible
b with T1(b) = empty exactly whenever empty is in Bad (always, for snarks).
Bicritical: exhaustive over all 2^(n-1)-1 nonempty even S.  Non-bicritical n<=24 (results_v1,
full lists): list failing S."""
import json, glob, collections
c = collections.Counter()
for f in glob.glob('results/*.jsonl'):
    for l in open(f):
        r = json.loads(l)
        if not r['bicritical']:
            continue
        ok = r['Bad'] == [[]] and r['Z22']['n_nonadmissible'] == 1 and r['Z4']['n_nonadmissible'] == 1
        c[(r['n'], 'C1_and_C2_hold_exhaustively' if ok else 'CHECK')] += 1
for k in sorted(c):
    print(k, c[k])
fails = collections.Counter()
for f in sorted(glob.glob('results_v1/*.jsonl')):
    for l in open(f):
        r = json.loads(l)
        if r['bicritical']:
            continue
        S = [tuple(i for i, x in enumerate(b) if x) for b in r['Z22']['nonadmissible']
             if any(b) and all(x in (0, 2) for x in b)]
        pairs = set(tuple(p) for p in r['noncol_pairs'])
        sizes = collections.Counter(len(s) for s in S)
        fails[(r['n'], tuple(sorted(sizes.items())), all(p in S for p in pairs))] += 1
print('non-bicritical: (n, sizes of failing S, all noncolourable pairs fail) : #graphs')
for k in sorted(fails):
    print(' ', k, fails[k])
