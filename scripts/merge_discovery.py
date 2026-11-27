#!/usr/bin/env python3
"""Merge discovery/*.json scout outputs into the ledger as CANDIDATE records."""
import json, glob, os, sys, re
sys.path.insert(0, os.path.dirname(__file__))
import ledger
existing = ledger.load()
n_new = n_skip = 0
for f in sorted(glob.glob(os.path.join(ledger.ROOT, 'discovery', '*.json'))):
    try: data = json.load(open(f))
    except Exception as e: print('BAD', f, e); continue
    src = os.path.basename(f)[:-5]
    for r in data:
        slug = re.sub(r'[^a-z0-9-]', '-', r['slug'].lower()).strip('-')
        if slug in existing: continue
        N = r.get('N_estimate'); T = r.get('T_estimate')
        try: N = int(N)
        except: N = 2
        try: T = float(T)
        except: T = 0.1
        flagged = r['slug'].startswith('FLAG-') or T == 0
        status = 'SKIPPED' if flagged else 'CANDIDATE'
        title = (r.get('title') or r['slug']).replace('|', '/')[:90]
        rec = dict(slug=slug, status=status, N=N, T=T, title=title,
                   source_short=(r.get('source_type') or '')[:60].replace('|','/'),
                   discovery_file=src, scout_record=r,
                   note=('scout flagged as apparently solved: ' + str(r.get('last_known_status',''))[:200]) if flagged else 'discovered by scout')
        ledger.upsert(rec); existing[slug] = rec
        if flagged: n_skip += 1
        else: n_new += 1
print(f'merged: {n_new} new candidates, {n_skip} skipped-as-solved')
ledger.status()
