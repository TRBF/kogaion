#!/usr/bin/env python3
"""Create problems/<slug>/statement.md from the scout record for given slugs."""
import sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
import ledger
recs = ledger.load()
for slug in sys.argv[1:]:
    r = recs[slug]; s = r.get('scout_record') or {}
    d = os.path.join(ledger.ROOT, 'problems', slug)
    for sub in ('attempts', 'compute', 'lean'): os.makedirs(os.path.join(d, sub), exist_ok=True)
    def fmt(v): return v if isinstance(v, str) else json.dumps(v, ensure_ascii=False, indent=1)
    md = f"""# {r['title']}

**Slug:** `{slug}`
**Source:** {fmt(s.get('source',''))}
**Source type:** {fmt(s.get('source_type',''))}

## Exact statement (verbatim from source, as recorded by scout)

{fmt(s.get('statement',''))}

## Reading fixed at intake
(orchestrator, before any solver: if the source is a question, the published precise form quoted VERBATIM with citation from the lit-checker's PRECISE FORM. A reading not quoted from the source is not a target. Frozen once the slug is IN_PROGRESS.)

## Notability evidence
{fmt(s.get('notability_evidence',''))}

## Known partial results (per scout)
{fmt(s.get('partial_results',''))}

## Last known status (per scout, {r.get('t','')})
{fmt(s.get('last_known_status',''))}

## Tractability notes (per scout)
{fmt(s.get('tractability_notes',''))}

## Shape and target (per scout)
shape: {fmt(s.get('shape','?'))}; settles listed statement: {fmt(s.get('settles_listed_statement','?'))}
target: {fmt(s.get('target',''))}
target_size: {fmt(s.get('target_size',''))}
lean_route: {fmt(s.get('lean_route',''))}
formal_statement_exists: {fmt(s.get('formal_statement_exists',''))}
pre_check: {fmt(s.get('pre_check',''))}

## Scores (orchestrator, initial)
N = {r.get('N')}, T = {r.get('T')}
"""
    open(os.path.join(d, 'statement.md'), 'w').write(md)
    print('wrote', d)
