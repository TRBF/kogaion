"""Summarise results/*.jsonl into a table (stdout) and results/summary.json."""
import json, glob, collections
rows = collections.OrderedDict()
allrecs = []
def key(f):
    return (f.split('/')[-1].split('_')[0], int(f.split('_')[-1].split('.')[0]))
for f in sorted(glob.glob('results/*.jsonl'), key=key):
    c = collections.Counter()
    for l in open(f):
        r = json.loads(l)
        allrecs.append(r)
        c['graphs'] += 1
        c['snark_ok'] += int(r['cubic'] and r['girth'] >= 5 and r['cyc4'] and not r['colourable'])
        c['bicritical'] += int(r['bicritical'])
        c['critical'] += int(r['critical'])
        for g in ('Z22', 'Z4'):
            d = r.get(g, {})
            if r['bicritical']:
                if d.get('almost_connected') is True:
                    c[f'bicrit_almost_{g}'] += 1
                else:
                    c[f'bicrit_NOT_almost_or_error_{g}'] += 1
            else:
                if d.get('almost_connected') is False:
                    c[f'nonbicrit_fails_{g}'] += 1
                else:
                    c[f'nonbicrit_unexpected_{g}'] += 1
    rows[f] = dict(c)
for f, c in rows.items():
    print(f, c)
json.dump(rows, open('results/summary.json', 'w'), indent=1)
