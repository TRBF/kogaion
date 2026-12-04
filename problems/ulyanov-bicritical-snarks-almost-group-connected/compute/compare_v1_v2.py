"""Compare non-admissible counts: v1 (sampling-cover level 1, no orbit reduction)
vs v2 (meet-in-the-middle level 1, Aut-orbit reduction)."""
import json, glob
v1 = {}
for f in glob.glob('results_v1/*.jsonl'):
    for l in open(f):
        r = json.loads(l); v1[r['g6']] = (r['Z22']['n_nonadmissible'], r['Z4']['n_nonadmissible'], len(r['Bad']))
ok = bad = 0
for f in glob.glob('results/*.jsonl'):
    for l in open(f):
        r = json.loads(l)
        if r['g6'] in v1:
            t = (r['Z22']['n_nonadmissible'], r['Z4']['n_nonadmissible'], len(r['Bad']))
            if t == v1[r['g6']]: ok += 1
            else: bad += 1; print('MISMATCH', r['g6'], t, v1[r['g6']])
print('v1/v2 agreement:', ok, 'graphs agree,', bad, 'disagree')
