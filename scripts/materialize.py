#!/usr/bin/env python3
"""Create problems/<slug>/statement.md from the scout record for given slugs."""
import sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
import ledger
recs = ledger.load()
for slug in sys.argv[1:]:
    r = recs[slug]; s = r['scout_record']
    d = os.path.join(ledger.ROOT, 'problems', slug)
    for sub in ('attempts', 'compute', 'lean'): os.makedirs(os.path.join(d, sub), exist_ok=True)
    def fmt(v): return v if isinstance(v, str) else json.dumps(v, ensure_ascii=False, indent=1)
    md = f"""# {r['title']}

**Slug:** `{slug}`  
**Source:** {fmt(s.get('source',''))}  
**Source type:** {fmt(s.get('source_type',''))}

## Exact statement (verbatim from source, as recorded by scout)

{fmt(s.get('statement',''))}

## Notability evidence
{fmt(s.get('notability_evidence',''))}

## Known partial results (per scout)
{fmt(s.get('partial_results',''))}

## Last known status (per scout, {r.get('t','')})
{fmt(s.get('last_known_status',''))}

## Tractability notes (per scout)
{fmt(s.get('tractability_notes',''))}

## Scores (orchestrator, initial)
N = {r['N']}, T = {r['T']}
"""
    open(os.path.join(d, 'statement.md'), 'w').write(md)
    print('wrote', d)
