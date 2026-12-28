#!/usr/bin/env python3
"""Ledger management: upsert problem records, regenerate STATUS.md and RESUME.md.

Usage:
  ledger.py upsert '<json>' [...] [--force]   # merge fields into the record with the same slug (append-only log);
                                     # refused (exit 2, nothing written) when the status's required fields are
                                     # missing or invalid (ledger.REQUIRED); --force marks the line forced: true (repair only)
  ledger.py fields                    # the required fields per status (ledger.REQUIRED) and the enum vocabularies
  ledger.py status                    # regenerate STATUS.md and RESUME.md (also site/data/ledger.json for the website)
  ledger.py cost [slug]               # subagent tokens per agent and model from the raw ledger lines (ORCHESTRATOR §7.1)
  ledger.py backlog                   # the flag lines that RESUME.md's Backlog section shows (ORCHESTRATOR §8)
  ledger.py show <slug>
  ledger.py list [STATUS]             # slug status N T title | next: <next_step> | revisit_if: ... (STALLED)
  ledger.py scoreboard                # markdown table of SOLVED_*/PARTIAL results
  ledger.py readme                    # rewrite the scoreboard block in README.md
  ledger.py journey                   # one row per problem: status, journey glyph strip, event count
  ledger.py journey <slug-prefix>     # one problem's full timeline + what exists under problems/<slug>/
  ledger.py journey ... --full --no-color --all
  ledger.py register --api URL --name NAME --accept-licence   # join the shared ledger
  ledger.py sync                      # push/pull with the shared ledger
  ledger.py submit                    # submit a claim to the shared ledger
  ledger.py review                    # review maintainer-gated submissions
  ledger.py status-shared             # show shared-ledger problem status
  ledger.py link-github                                       # attach your GitHub identity to an existing lab (leaderboard)

Record fields beyond status/N/T/title (all plain keys merged by upsert):
  next_step    the exact instruction for the next subagent dispatch on this record: agent type, inputs, output
               path, the decision it feeds (ORCHESTRATOR §1.4). Never a single word.
  inflight     list of {role, out, started, retry} for subagents currently dispatched on the record (§8).
  target       the verbatim sub-statement one solving round attacks, with its size count (§4).
  lean_route   witness | argument | none (§4, copied from the lit-checker's LEAN ROUTE line).
  formal_route WITNESS | REFLECT | DECIDE-SMALL | PROOF-MATHLIB | PROOF-GAP | NONE (§3b); L the 0-3 score it implies.
  lean / lean_statement / lean_reason, novelty, claim_type, claim_files, stall_reason, revisit_if, best_partial,
  round, critiqued, triage, triage_note, parent, stalled, side_results: see `ledger.py fields` and ORCHESTRATOR §6.
Cost fields (ORCHESTRATOR §7.1), written by the orchestrator on the upsert that records each dispatch's report, or alone
for a dispatch that returned nothing: agent (the subagent type), model_used (opus | sonnet | haiku, or a full model id),
tokens_in / tokens_out (or tokens_total when the harness reports only a total), escalated_from (the cheaper model whose
run was INCOMPLETE WORK and re-dispatched on Opus). `cost` sums them over every line, so later lines never overwrite them.
Meta records have a slug starting with '_' (e.g. `_operator`, status POLICY) and never appear in the queue tables.
"""
import json, sys, os, re, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # scripts/ on sys.path, for kogaion_sync
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LEDGER = os.path.join(ROOT, 'ledger.jsonl')
STATUS = os.path.join(ROOT, 'STATUS.md')
ORDER = ['SOLVED_FORMAL','SOLVED_INFORMAL','PARTIAL','UNVERIFIED','IN_PROGRESS','OPEN','CANDIDATE','PARKED',
         'STALLED','REJECTED','KNOWN_RESULT','ALREADY_SOLVED','AMBIGUOUS','SKIPPED']
TRANSIENT = {'LITCHECK', 'POLICY'}   # mid-pipeline / meta statuses: no field requirements, not in ORDER
# Fields a MERGED record (existing record updated by this upsert) must carry to hold a status.
# Single source of truth: lint imports it, `ledger.py fields` prints it; other changes extend these lists.
REQUIRED = {
    'OPEN':            ['N', 'T', 'lit_verdict', 'next_step'],
    'IN_PROGRESS':     ['round', 'next_step'],
    'UNVERIFIED':      ['claimed_result', 'claim_type', 'claim_files', 'next_step'],
    'PARTIAL':         ['result_summary', 'verification_level', 'novelty', 'lean'],
    'SOLVED_INFORMAL': ['result_summary', 'verification_level', 'novelty', 'lean'],
    'SOLVED_FORMAL':   ['result_summary', 'verification_level', 'novelty', 'lean'],
    'STALLED':         ['stall_reason', 'revisit_if', 'best_partial'],
    'REJECTED':        ['verification_report', 'claimed_result'],
}
ALWAYS = ['note']
COST_FIELDS = ('agent', 'model_used', 'tokens_in', 'tokens_out', 'tokens_total', 'escalated_from')  # §7.1, per dispatch
TOKEN_FIELDS = ('tokens_in', 'tokens_out', 'tokens_total')
MODEL_TIERS = ('opus', 'sonnet', 'haiku')       # Claude Code model aliases; a full model id names its tier in it
AGENTS = {'scout', 'lit-checker', 'solver', 'computer', 'critic', 'verifier', 'verifier-fidelity', 'verifier-steps',
          'verifier-recompute', 'formalizer', 'general-purpose'}
# a status-less upsert with only these keys needs no note (§8; cost fields of a dispatch that returned nothing, §7.1)
BOOKKEEPING = {'slug', 'inflight', 'next_step', 't', *COST_FIELDS}
STALL_REASONS = {'SHARED_OBSTRUCTION', 'CRITIC_NO_DIRECTION', 'BUDGET', 'COMPUTE_LIMIT', 'VERIFIER_FATAL'}
LEAN_VALUES = {'yes', 'partial', 'none', 'pending'}
NOVELTY_VALUES = {'new', 'independent_reproof', 'known'}          # same vocabulary as kogaion_sync --novelty
CLAIM_TYPES = {'FULL_PROOF', 'DISPROOF', 'PARTIAL_PROOF', 'COMPUTATION'}
LIT_VERDICT_RE = re.compile(r'^(OPEN|SOLVED|PARTIALLY SOLVED|AMBIGUOUS|KNOWN_RESULT)\b')  # lit-checker VERDICT line words
UNKNOWN_OK = {'best_partial', 'revisit_if', 'claim_files'}         # the only fields that may hold 'unknown: <why>'
RESULT_STATUSES = {'PARTIAL', 'SOLVED_INFORMAL', 'SOLVED_FORMAL'}
# A verification report counts only if it carries a verdict (ORCHESTRATOR §6.5). Accepts the verifier template's
# '## Verdict' header, the lit-checker's 'VERDICT:' line, and summary files stating CORRECT/WRONG (archive-merged records).
VERDICT_RE = re.compile(r'(?im)^##\s*verdict|\bverdict:|\b(CORRECT|WRONG)\b')
WORKABLE_T = 0.15   # §4: OPEN with T >= this and a counted target is "workable"; §8 refills below 5 of them
ACTIVE = ('OPEN', 'IN_PROGRESS', 'UNVERIFIED')

def load():
    recs = {}
    if os.path.exists(LEDGER):
        for line in open(LEDGER):
            line=line.strip()
            if not line: continue
            r=json.loads(line)
            slug=r['slug']
            cur=recs.get(slug,{})
            # history is append-only
            hist=cur.get('history',[])
            for k,v in r.items():
                if k=='history': continue
                if k=='note' and v:
                    hist.append({'t':r.get('t'),'note':v})
                else:
                    cur[k]=v
            cur['history']=hist
            recs[slug]=cur
    return recs

def load_events(path=None):
    """Raw ledger lines in file order, one dict per line, with each line's own status.

    load() merges fields per slug and loses which line set which status; the journey
    view needs the per-line sequence. Malformed lines are skipped with a stderr note.
    """
    path = path or LEDGER
    out = []
    if not os.path.exists(path): return out
    with open(path) as f:
        for n, line in enumerate(f, 1):
            line = line.strip()
            if not line: continue
            try:
                out.append(json.loads(line))
            except json.JSONDecodeError:
                print(f"ledger: skipping malformed line {n}", file=sys.stderr)
    return out

def _parse_t(t):
    try:
        d = datetime.datetime.fromisoformat(str(t).replace('Z', '+00:00'))
        return d if d.tzinfo else d.replace(tzinfo=datetime.timezone.utc)
    except (TypeError, ValueError): return None

def _hours_since(t, now=None):
    d = _parse_t(t)
    if d is None: return None
    now = now or datetime.datetime.now(datetime.timezone.utc)
    return round((now - d).total_seconds() / 3600, 1)

def scan_events(events=None):
    """One pass over the raw lines -> {slug: {'status_line': last line with a status key,
    'lean_t': t of the last line with a lean key, 'entered': (status, t of the first line of the current
    consecutive run of that status; lines without a status do not break a run)}}."""
    out = {}
    for l in (events if events is not None else load_events()):
        slug = l.get('slug')
        if not isinstance(slug, str): continue
        e = out.setdefault(slug, {'status_line': None, 'lean_t': None, 'entered': None})
        if 'status' in l:
            e['status_line'] = l
            if not e['entered'] or e['entered'][0] != l['status']: e['entered'] = (l['status'], l.get('t'))
        if 'lean' in l: e['lean_t'] = l.get('t')
    return out

def state_entered(events=None):
    return {s: e['entered'] for s, e in scan_events(events).items() if e['entered']}

def hours_in_state(slug, events=None):
    e = state_entered(events).get(slug)
    return _hours_since(e[1]) if e else None

def lean_state(r):
    v = str(r.get('lean') or '').lower()
    if v == 'yes': return 'yes'
    if v == 'partial': return 'partial'
    if os.path.exists(os.path.join(ROOT, 'problems', r['slug'], 'lean', 'INFEASIBLE.md')): return 'infeasible'
    return 'none'

def meta(r): return str(r.get('slug', '')).startswith('_')

def _num(v):
    try: return float(v)
    except (TypeError, ValueError): return None

def prio(r):
    """§4 priority = N × T × (1 + L/3); L absent counts as 0, so a lab without Lean ranks by N × T."""
    n, t = _num(r.get('N')), _num(r.get('T'))
    if n is None or t is None: return 0.0
    return n * t * (1 + (_num(r.get('L')) or 0) / 3)

def scored_open(recs):
    """§8's 'OPEN, scored': status OPEN with numeric N and T."""
    return [r for r in recs.values() if r.get('status') == 'OPEN' and _num(r.get('N')) is not None and _num(r.get('T')) is not None]

def workable(recs):
    """§4: OPEN, scored, T >= 0.15 and a counted target. PARKED and T < 0.15 never count."""
    return [r for r in scored_open(recs) if _num(r.get('T')) >= WORKABLE_T and r.get('target')]

def verdict_reports(slug, root=None):
    """Names of problems/<slug>/verification*.md files that contain a verdict."""
    d = os.path.join(root or ROOT, 'problems', slug)
    if not os.path.isdir(d): return []
    out = []
    for n in sorted(os.listdir(d)):
        if n.startswith('verification') and n.endswith('.md'):
            try:
                if VERDICT_RE.search(open(os.path.join(d, n), encoding='utf-8', errors='replace').read()): out.append(n)
            except OSError: pass
    return out

def unfinished_rows(recs=None, now=None):
    """(slug, status, hours since the record's last ledger line, verdict-report names) for every
    UNVERIFIED or IN_PROGRESS record, UNVERIFIED first, oldest first."""
    recs = recs if recs is not None else load()
    rows = []
    for r in recs.values():
        if r.get('status') not in ('UNVERIFIED', 'IN_PROGRESS'): continue
        rows.append((r['slug'], r['status'], _hours_since(r.get('t'), now), verdict_reports(r['slug'])))
    rows.sort(key=lambda x: (x[1] != 'UNVERIFIED', -(x[2] or 0)))
    return rows

def formalization_due(recs, scan=None):
    """Records in RESULT_STATUSES whose §6.4 formalization is owed: lean missing/invalid, pending for > 7 days,
    or none without lean/INFEASIBLE.md. Archive lines (submitted_by) are another lab's work and are excluded."""
    scan = scan if scan is not None else scan_events()
    out = []
    for r in recs.values():
        if r.get('status') not in RESULT_STATUSES: continue
        e = scan.get(r['slug']) or {}
        if 'submitted_by' in (e.get('status_line') or {}): continue
        lean = r.get('lean')
        age = _hours_since(e.get('lean_t'))
        due = (lean not in LEAN_VALUES
               or (lean == 'pending' and (age is None or age > 7 * 24))
               or (lean == 'none' and not os.path.exists(os.path.join(ROOT, 'problems', r['slug'], 'lean', 'INFEASIBLE.md'))))
        if due: out.append((r['slug'], r['status'], lean if lean is not None else 'missing'))
    return out

# ---------------------------------------------------------------- upsert and its gate

def missing_fields(cur, obj):
    """Problems the merged record (cur updated by obj) would have for obj's status; [] when none.
    Status-less upserts are checked only for ALWAYS, and not at all when they are pure bookkeeping
    (keys within BOOKKEEPING: inflight / next_step, ORCHESTRATOR §8)."""
    merged = {**cur, **obj}
    st = obj.get('status')
    out = []
    if 'status' in obj: need = list(ALWAYS) + REQUIRED.get(st, [])
    elif set(obj) <= BOOKKEEPING: need = []
    else: need = list(ALWAYS)
    for f in need:
        v = merged.get(f)
        if v in (None, '') or (isinstance(v, str) and v.startswith('unknown:') and f not in UNKNOWN_OK):
            out.append(f)
    if st is not None and st not in ORDER and st not in TRANSIENT:
        out.append(f"status {st!r} unknown")
    if st == 'OPEN' and merged.get('lit_verdict') and not LIT_VERDICT_RE.match(str(merged['lit_verdict'])):
        out.append('lit_verdict must start with OPEN|SOLVED|PARTIALLY SOLVED|AMBIGUOUS|KNOWN_RESULT')
    if st == 'UNVERIFIED' and merged.get('claim_type') not in CLAIM_TYPES:
        out.append('claim_type in ' + '|'.join(sorted(CLAIM_TYPES)))
    if st in RESULT_STATUSES:
        if merged.get('lean') not in LEAN_VALUES: out.append('lean in yes|partial|none|pending')
        if merged.get('lean') == 'none' and not merged.get('lean_reason'): out.append('lean_reason (required with lean: none)')
        if merged.get('novelty') not in NOVELTY_VALUES: out.append('novelty in new|independent_reproof|known')
    if st == 'SOLVED_FORMAL' and merged.get('lean') != 'yes':
        out.append('lean: yes (SOLVED_FORMAL requires a kernel-checked proof, §6.4(i))')
    if st == 'STALLED' and merged.get('stall_reason') not in STALL_REASONS:
        out.append('stall_reason in ' + '|'.join(sorted(STALL_REASONS)))
    out += cost_problems(obj)
    return out

def model_tier(m):
    """'opus' | 'sonnet' | 'haiku' for an alias or a full model id (claude-sonnet-5-5 -> sonnet); None if unrecognised."""
    m = str(m or '').lower()
    return next((t for t in MODEL_TIERS if t in m), None)

def cost_problems(obj):
    """Invalid cost fields on this upsert (they are per-dispatch, so only the upsert's own keys are checked)."""
    out = []
    for f in TOKEN_FIELDS:
        if f in obj and (isinstance(obj[f], bool) or not isinstance(obj[f], int) or obj[f] < 0):
            out.append(f'{f} must be a non-negative integer')
    for f in ('model_used', 'escalated_from'):
        if f in obj and model_tier(obj[f]) is None:
            out.append(f'{f} must name opus|sonnet|haiku (alias or full model id)')
    if 'agent' in obj and obj['agent'] not in AGENTS:
        out.append('agent in ' + '|'.join(sorted(AGENTS)))
    if any(f in obj for f in TOKEN_FIELDS) and not ('agent' in obj and 'model_used' in obj):
        out.append('token fields travel with agent and model_used')
    if 'escalated_from' in obj and model_tier(obj.get('model_used')) != 'opus':
        out.append('escalated_from is set only on the Opus re-dispatch (model_used: opus)')
    return out

def _refuse(obj, cur, miss):
    print(f"upsert refused for {obj.get('slug')} -> {obj.get('status', cur.get('status'))}: missing/invalid "
          f"{'; '.join(miss)}. Fill them from the report in front of you, or pass --force (repair only).", file=sys.stderr)

def upsert(obj, force=False):
    cur = load().get(obj.get('slug')) or {}
    prev = dict(cur) if cur else None
    miss = missing_fields(cur, obj)
    if miss and not force:
        _refuse(obj, cur, miss); sys.exit(2)
    if miss:
        obj['forced'] = True
    obj['t']=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')
    with open(LEDGER,'a') as f: f.write(json.dumps(obj,ensure_ascii=False)+'\n')
    # recompute the merged record the same way load() would, without re-reading the file
    merged = dict(cur)
    hist = list(merged.get('history', []))
    for k, v in obj.items():
        if k == 'history': continue
        if k == 'note' and v:
            hist.append({'t': obj.get('t'), 'note': v})
        else:
            merged[k] = v
    merged['history'] = hist
    try:
        import kogaion_sync  # scripts/ on sys.path when run as a script
        kogaion_sync.set_root(ROOT)  # follow a caller's ROOT override; never write this checkout's outbox by accident
        # merged moved the note into history (as load() does); record_transition needs this upsert's raw note
        kogaion_sync.record_transition(prev, {**merged, "note": obj.get("note")})
    except Exception as e:  # never break the local ledger
        print(f"shared ledger (ignored): {e}", file=sys.stderr)

def upsert_many(objs, force=False):
    """Validate every object against the ledger plus the earlier objects for the same slug, then write all
    or nothing (a refusal with several arguments must not leave a half-written batch)."""
    recs = load(); refused = False
    for o in objs:
        cur = recs.get(o.get('slug')) or {}
        miss = missing_fields(cur, o)
        if miss: _refuse(o, cur, miss); refused = True
        recs[o.get('slug')] = {**cur, **{k: v for k, v in o.items() if k != 'note'}}
    if refused and not force: sys.exit(2)
    for o in objs: upsert(o, force)

def fields():
    out = []
    for s in ORDER:
        if s in REQUIRED: out.append(f"{s}: {', '.join(REQUIRED[s])}")
    out.append("always: " + ', '.join(ALWAYS) + " (except status-less bookkeeping upserts carrying only inflight / next_step)")
    out.append("stall_reason: " + ' | '.join(sorted(STALL_REASONS)))
    out.append("lean: " + ' | '.join(sorted(LEAN_VALUES)) + "  (lean_reason required with none; SOLVED_FORMAL requires yes)")
    out.append("novelty: " + ' | '.join(sorted(NOVELTY_VALUES)))
    out.append("claim_type: " + ' | '.join(sorted(CLAIM_TYPES)))
    out.append("lit_verdict starts with: OPEN | SOLVED | PARTIALLY SOLVED | AMBIGUOUS | KNOWN_RESULT")
    out.append("'unknown: <why>' accepted only for: " + ', '.join(sorted(UNKNOWN_OK)))
    out.append("cost (per dispatch, §7.1): agent in " + ' | '.join(sorted(AGENTS)) + "; model_used / escalated_from name "
               + ' | '.join(MODEL_TIERS) + "; " + ', '.join(TOKEN_FIELDS) + " non-negative integers, with agent and model_used")
    return '\n'.join(out)

# ---------------------------------------------------------------- cost (ORCHESTRATOR §7.1)

def line_tokens(e):
    """Tokens one ledger line records: tokens_total when given, else tokens_in + tokens_out; None when it records none."""
    if isinstance(e.get('tokens_total'), int): return e['tokens_total']
    if any(isinstance(e.get(f), int) for f in ('tokens_in', 'tokens_out')):
        return sum(e.get(f) or 0 for f in ('tokens_in', 'tokens_out') if isinstance(e.get(f), int))
    return None

def cost_by_slug(events=None):
    """{slug: total tokens} over every raw ledger line (the merged record keeps only the last dispatch's fields)."""
    out = {}
    for e in (events if events is not None else load_events()):
        n = line_tokens(e)
        if n is not None: out[e.get('slug')] = out.get(e.get('slug'), 0) + n
    return out

def cost_rows(slug=None, events=None):
    """[(agent, model tier, dispatches, tokens_in, tokens_out, total, escalations)] summed over the raw lines."""
    agg = {}
    for e in (events if events is not None else load_events()):
        if slug and e.get('slug') != slug: continue
        n = line_tokens(e)
        if n is None and 'model_used' not in e: continue
        key = (str(e.get('agent') or '?'), model_tier(e.get('model_used')) or str(e.get('model_used') or '?'))
        a = agg.setdefault(key, [0, 0, 0, 0, 0])
        a[0] += 1
        a[1] += e.get('tokens_in') if isinstance(e.get('tokens_in'), int) else 0
        a[2] += e.get('tokens_out') if isinstance(e.get('tokens_out'), int) else 0
        a[3] += n or 0
        a[4] += 1 if e.get('escalated_from') else 0
    return [(*k, *v) for k, v in sorted(agg.items(), key=lambda kv: -kv[1][3])]

def cost_report(slug=None, events=None):
    rows = cost_rows(slug, events)
    head = f"cost for {slug}" if slug else "cost, all problems"
    if not rows:
        return f"{head}: no dispatch with agent/model_used/tokens recorded yet (ORCHESTRATOR §7.1)"
    out = [head, "| agent | model | dispatches | tokens_in | tokens_out | total | escalated to opus |", "|---|---|---|---|---|---|---|"]
    for r in rows: out.append("| " + " | ".join(str(c) for c in r) + " |")
    tot = sum(r[5] for r in rows)
    by_tier = {}
    for r in rows: by_tier[r[1]] = by_tier.get(r[1], 0) + r[5]
    out.append(f"total {tot} tokens; " + ", ".join(f"{t} {n}" for t, n in sorted(by_tier.items(), key=lambda kv: -kv[1]))
               + f"; escalations {sum(r[6] for r in rows)}")
    return '\n'.join(out)

# ---------------------------------------------------------------- generated views

def export_site(recs=None, path=None, lines=None):
    """Write site/data/ledger.json: everything the static website needs, in sync with STATUS.md.

    `lines` are the raw ledger lines (load_events()); each problem gets a `journey` object from them
    (scripts/journey.py export_journey) for the website's orrery and sigil figures.
    """
    import journey  # scripts/ is on sys.path when ledger.py runs; tests insert it
    recs = recs if recs is not None else load()
    lines = lines if lines is not None else load_events()
    path = path or os.path.join(ROOT, 'site', 'data', 'ledger.json')  # ROOT may be overridden by callers
    if path == os.path.join(ROOT, 'site', 'data', 'ledger.json') and not os.path.isdir(os.path.join(ROOT, 'site')):
        return  # sparse install without the website: nothing to export
    counts = {}
    for r in recs.values(): counts[r.get('status','?')] = counts.get(r.get('status','?'),0)+1
    out = []
    for r in recs.values():
        sr = r.get('scout_record') or {}
        out.append({
            'slug': r['slug'], 'status': r.get('status'), 'title': r.get('title', r['slug']),
            'N': _num(r.get('N')), 'T': _num(r.get('T')), 'L': _num(r.get('L')),
            'target': r.get('target'), 'lean_route': r.get('lean_route'),
            'formal_route': r.get('formal_route',''), 'lean': r.get('lean',''), 'lean_statement': r.get('lean_statement',''),
            'source_short': r.get('source_short',''), 'source': sr.get('source',''),
            'statement': sr.get('statement',''), 'partial_results': sr.get('partial_results',''),
            'lit_verdict': r.get('lit_verdict',''), 'claimed_result': r.get('claimed_result',''),
            'result_summary': r.get('result_summary',''), 'verification_level': r.get('verification_level',''),
            'blocked_on_human': r.get('blocked_on_human',''),
            'writeup_pdf': os.path.exists(os.path.join(ROOT,'problems',r['slug'],'writeup.pdf')),
            'updated': r.get('t'), 'history': r.get('history', []),
            'journey': journey.export_journey(r['slug'], lines, r),
        })
    out.sort(key=lambda r: ((ORDER.index(r['status']) if r['status'] in ORDER else 99), r['slug']))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path,'w') as f:
        json.dump({'generated': datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'),
                   'counts': counts, 'order': ORDER, 'problems': out}, f, ensure_ascii=False, indent=0)
        f.write('\n')

def _cell(v, n=None):
    s = str(v if v is not None else '').replace('|', '\\|').replace('\n', ' ')
    return s if n is None else s[:n]

def _last_note(r, n=300):
    return (r['history'][-1]['note'] if r.get('history') else '')[:n]

def backlog_counts(recs):
    untriaged = [r for r in recs.values() if r.get('status') == 'CANDIDATE' and not r.get('lit_verdict') and not r.get('triage')]
    return {'untriaged': len(untriaged), 'untriaged_n4': sum(1 for r in untriaged if (_num(r.get('N')) or 0) >= 4),
            'scored_open': len(scored_open(recs)), 'workable': len(workable(recs)),
            'stalled': sum(1 for r in recs.values() if r.get('status') == 'STALLED')}

def backlog(recs=None, events=None):
    """Flag lines, in §8 order (verify, formalize, next_step, triage); `flags: none` when nothing is tripped."""
    recs = recs if recs is not None else load()
    entered = state_entered(events)
    flags = []
    unv = []
    for r in recs.values():
        if r.get('status') != 'UNVERIFIED': continue
        e = entered.get(r['slug']); h = _hours_since(e[1]) if e else None
        if h is not None and h > 6: unv.append((h, r['slug']))
    for h, slug in sorted(unv, reverse=True):
        flags.append(f"VERIFY: {slug} UNVERIFIED for {h} h — dispatch a verifier unless one is already running (§6)")
    form = sorted(r['slug'] for r in recs.values() if r.get('status') in ('PARTIAL', 'SOLVED_INFORMAL') and lean_state(r) in ('none', 'partial'))
    if form:
        flags.append(f"FORMALIZE: {len(form)} PARTIAL/INFORMAL without Lean or lean/INFEASIBLE.md — formalizer feasibility pass or honest INFEASIBLE.md (§6.4): {', '.join(form)}")
    ns = sorted(r['slug'] for r in recs.values() if r.get('status') in ('UNVERIFIED', 'IN_PROGRESS') and not r.get('next_step'))
    if ns:
        flags.append(f"NEXT_STEP: {', '.join(ns)} — set next_step on each before dispatching anything else")
    c = backlog_counts(recs)
    if c['workable'] < 5:
        flags.append(f"TRIAGE: {c['workable']} workable OPEN (< 5; T >= {WORKABLE_T} with a counted target) — lit-check CANDIDATEs (§3), "
                     f"{c['untriaged_n4']} untriaged with N>=4; run discovery (§2) only if lit-check cannot fill the queue")
    return flags or ['flags: none']

def counts_line(recs):
    c = backlog_counts(recs)
    return (f"counts: untriaged CANDIDATE {c['untriaged']} (N>=4: {c['untriaged_n4']}), scored OPEN {c['scored_open']}, "
            f"workable OPEN {c['workable']}, STALLED {c['stalled']}")

def resume(recs=None, events=None):
    """Write RESUME.md from the ledger: operator priority, backlog flags, do-first list. Never hand-edited."""
    recs = recs if recs is not None else load()
    events = events if events is not None else load_events()
    entered = state_entered(events)
    now = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='minutes')
    out = [f"# RESUME — generated {now}; do not edit. Set next_step / note on records instead (scripts/ledger.py upsert).", ""]
    out.append("## Operator priority")
    op = (recs.get('_operator') or {}).get('history') or []
    out += [f"- {str(h.get('t') or '')[:10]}: {h.get('note', '')}" for h in reversed(op[-5:])] or ["_none set_"]
    out += ["", "## Backlog", counts_line(recs)] + backlog(recs, events)
    out += ["", "## Do first: UNVERIFIED, then IN_PROGRESS"]
    first = [r for r in recs.values() if r.get('status') in ('UNVERIFIED', 'IN_PROGRESS')]
    first.sort(key=lambda r: (r['status'] != 'UNVERIFIED', -(_hours_since((entered.get(r['slug']) or (None, None))[1]) or 0)))
    for r in first:
        e = entered.get(r['slug']); h = _hours_since(e[1]) if e else None
        out.append(f"- {r['slug']} [{r['status']}, {h if h is not None else '?'} h in state] next: {r.get('next_step') or 'UNSET — set next_step'}")
        out.append(f"  last note: {_last_note(r)}")
    if not first: out.append("_none_")
    out += ["", "## Paused (OPEN with next_step set)"]
    paused = sorted((r for r in recs.values() if r.get('status') == 'OPEN' and r.get('next_step')), key=lambda r: -prio(r))
    out += [f"- {r['slug']} [OPEN, prio={round(prio(r), 2)}] next: {r['next_step']}" for r in paused] or ["_none_"]
    out += ["", "## Formalization backlog"]
    fb = [r for r in recs.values() if r.get('status') in ('PARTIAL', 'SOLVED_INFORMAL') and lean_state(r) != 'yes']
    fb.sort(key=lambda r: (lean_state(r) == 'infeasible', r['slug']))
    for r in fb:
        ls = lean_state(r)
        if ls == 'infeasible': out.append(f"- {r['slug']} [{r['status']}, lean=infeasible] (INFEASIBLE.md written)")
        else: out.append(f"- {r['slug']} [{r['status']}, lean={ls}] next: {r.get('next_step') or 'formalizer feasibility pass (§6.4) or lean/INFEASIBLE.md'}")
    if not fb: out.append("_none_")
    out += ["", "## Blocked on human"]
    out += [f"- {r['slug']}: {r['blocked_on_human']}" for r in recs.values() if r.get('blocked_on_human')] or ["_none_"]
    out += ["", "## Top of queue"]
    paused_slugs = {r['slug'] for r in paused}
    top = sorted((r for r in scored_open(recs) if r['slug'] not in paused_slugs), key=lambda r: -prio(r))[:5]
    out += [f"- {r['slug']} prio={round(prio(r), 2)} N={r.get('N')} T={r.get('T')} — {r.get('title', '')}" for r in top]
    cands = [r for r in recs.values() if r.get('status') == 'CANDIDATE' and (_num(r.get('N')) or 0) >= 4 and not r.get('lit_verdict')]
    cands.sort(key=lambda r: str(r.get('t') or ''))
    out += [f"- CANDIDATE {r['slug']} N={r.get('N')} — {r.get('title', '')}" for r in cands[:2]]
    if not top and not cands: out.append("_none_")
    out += ["", "Per-problem history: scripts/ledger.py journey <slug>"]
    open(os.path.join(ROOT, 'RESUME.md'), 'w').write('\n'.join(out) + '\n')

def status():
    recs=load()
    events = load_events()
    scan = scan_events(events)
    counts={}
    for r in recs.values(): counts[r.get('status','?')]=counts.get(r.get('status','?'),0)+1
    out=[]
    out.append(f"# STATUS — regenerated {datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='minutes')}\n")
    blocked=[r for r in recs.values() if r.get('blocked_on_human')]
    if blocked:
        out.append("## ⚠ QUESTIONS FOR THE HUMAN\n")
        for r in blocked: out.append(f"- **{r['slug']}**: {r['blocked_on_human']}")
        out.append("")
    due = formalization_due(recs, scan)
    if due:
        out.append("## ⏳ FORMALIZATION DUE (§6.4)\n")
        for slug, st, lean in due:
            out.append(f"- **{slug}** [{st}] lean: {lean} — dispatch formalizer, or write lean/INFEASIBLE.md")
        out.append("")
    unfinished = unfinished_rows(recs)
    if unfinished:
        out.append("## Unfinished work (re-dispatch before anything new; ORCHESTRATOR §6.5, §8)\n")
        out.append("| slug | status | h since last ledger line | verification report with verdict | action |\n|---|---|---|---|---|")
        for slug, st, h, reps in unfinished:
            if st == 'IN_PROGRESS': act = f"check problems/{slug}/compute/ and attempts/; resume or re-dispatch the same round"
            elif reps: act = "verdict on disk, ledger not updated: adjudicate and upsert"
            else: act = "no verdict on disk: dispatch verifier (§6.3); a verifier that returned without a report is DEAD, not a pass"
            out.append(f"| {slug} | {st} | {h if h is not None else '?'} | {', '.join(reps) or 'none'} | {act} |")
        out.append("")
    rows = []
    for r in recs.values():
        for e in (r.get('inflight') or []):
            try:
                rows.append((r['slug'], str(e.get('role', '?')), str(e.get('started', '')), str(e.get('retry', 0)), str(e.get('out', ''))))
            except Exception:
                rows.append((r.get('slug', '?'), '?', '?', '?', '?'))
    out.append("## In flight\n")
    if rows:
        out.append("| slug | role | started | retry | out |\n|---|---|---|---|---|")
        for row in sorted(rows): out.append("| " + " | ".join(_cell(c) for c in row) + " |")
    else:
        out.append("_none_")
    out.append("")
    out.append("## Backlog\n")
    out.append(counts_line(recs))
    out += backlog(recs, events)
    out.append("")
    out.append("## Counts per status\n")
    out.append("| status | count |\n|---|---|")
    for s in ORDER:
        if s in counts: out.append(f"| {s} | {counts[s]} |")
    for s in counts:
        if s not in ORDER: out.append(f"| {s} | {counts[s]} |")
    out.append("")
    res=[r for r in recs.values() if r.get('status') in RESULT_STATUSES]
    out.append("## Results (SOLVED_* / PARTIAL)\n")
    if not res: out.append("_none yet_")
    for r in sorted(res,key=lambda r: ORDER.index(r['status'])):
        out.append(f"- **[{r['status']}{' (stalled)' if r.get('stalled') else ''}] {r['slug']}** — {r.get('result_summary','')} "
                   f"(verification: {r.get('verification_level','none')}; lean: {r.get('lean','unset')}) — `problems/{r['slug']}/`")
    out.append("")
    q=[r for r in recs.values() if r.get('status') in ACTIVE and not meta(r)]
    q.sort(key=lambda r: -prio(r))
    spent = cost_by_slug(events)
    out.append("## Active queue (priority = N×T×(1+L/3); tokens = recorded subagent tokens, §7.1)\n")
    out.append("| slug | status | N | T | L | route | lean_route | prio | round | tokens | target | title | next step |\n|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for r in q:
        out.append("| " + " | ".join(_cell(c) for c in (
            r['slug'], r['status'], r.get('N',''), r.get('T',''), r.get('L',''), r.get('formal_route',''), r.get('lean_route',''),
            round(prio(r),2), r.get('round',''), spent.get(r['slug'], ''), _cell(r.get('target',''), 120), r.get('title',''), r.get('next_step',''))) + " |")
    out.append("")
    parked=[r for r in recs.values() if r.get('status') == 'PARKED']
    out.append("## Parked (lit-checked, not dispatched — §4)\n")
    if parked:
        out.append("| slug | N | T | reason (note) |\n|---|---|---|---|")
        for r in sorted(parked, key=lambda r: -prio(r)):
            out.append(f"| {r['slug']} | {_cell(r.get('N',''))} | {_cell(r.get('T',''))} | {_cell(_last_note(r, 160))} |")
    else:
        out.append("_none_")
    out.append("")
    other=[r for r in recs.values() if r.get('status') not in ACTIVE + ('PARKED',) and r.get('status') not in RESULT_STATUSES and not meta(r)]
    out.append("## Other (stalled / rejected / already solved / candidates / skipped)\n")
    out.append("| slug | status | title | note |\n|---|---|---|---|")
    for r in sorted(other,key=lambda r: (ORDER.index(r.get('status')) if r.get('status') in ORDER else 99, r['slug'])):
        last=_last_note(r, 160)
        if r.get('status') == 'STALLED' and (r.get('stall_reason') or r.get('revisit_if')):
            last = f"[{r.get('stall_reason','')}] revisit_if: {r.get('revisit_if','')} — {last}"
        out.append(f"| {r['slug']} | {r['status']} | {_cell(r.get('title',''))} | {_cell(last)} |")
    open(STATUS,'w').write('\n'.join(out)+'\n')
    export_site(recs)
    resume(recs, events)
    tail = f", unfinished: {len(unfinished)}" if unfinished else ""
    print(f"STATUS.md written: {len(recs)} records, {counts}{tail}")

def scoreboard():
    """Markdown table of SOLVED_* / PARTIAL results, for README.md."""
    recs=load()
    res=[r for r in recs.values() if r.get('status') in RESULT_STATUSES]
    res.sort(key=lambda r:(ORDER.index(r['status']),r['slug']))
    out=["| status | problem | result | verification |","|---|---|---|---|"]
    for r in res:
        summ=r.get('result_summary','').split('. ')[0].rstrip('.').replace('|','\\|')
        ver=r.get('verification_level','none')
        for tag,label in (('LEAN COMPLETE','Lean 4, 0 sorry'),('FORMAL (certificates)','Lean 4 certificates'),
                          ('DRAT','DRAT certificates + independent verifiers'),('independent','independent verifiers')):
            if tag in ver: ver=label; break
        else: ver=ver.split(';')[0][:60].replace('|','\\|')
        st = r['status'] + (' (stalled)' if r.get('stalled') else '')
        out.append(f"| {st} | [`{r['slug']}`](problems/{r['slug']}/) | {summ[:220]} | {ver} |")
    return '\n'.join(out)

def update_readme(path):
    txt=open(path).read()
    a,b='<!-- scoreboard:start -->','<!-- scoreboard:end -->'
    i,j=txt.index(a)+len(a),txt.index(b)
    open(path,'w').write(txt[:i]+'\n'+scoreboard()+'\n'+txt[j:])

if __name__=='__main__':
    cmd=sys.argv[1]
    if cmd=='upsert':
        force = '--force' in sys.argv[2:]
        upsert_many([json.loads(a) for a in sys.argv[2:] if a != '--force'], force)
        status()
    elif cmd=='fields': print(fields())
    elif cmd=='cost': print(cost_report(sys.argv[2] if len(sys.argv) > 2 else None))
    elif cmd=='status': status()
    elif cmd=='backlog':
        recs = load(); print(counts_line(recs)); print('\n'.join(backlog(recs)))
    elif cmd=='scoreboard': print(scoreboard())
    elif cmd=='readme': update_readme(os.path.join(ROOT,'README.md')); print('README.md scoreboard updated')
    elif cmd=='show': print(json.dumps(load()[sys.argv[2]],indent=1,ensure_ascii=False))
    elif cmd=='list':
        for r in load().values():
            if len(sys.argv)<3 or r.get('status')==sys.argv[2]:
                line = f"{r['slug']} {r.get('status')} {r.get('N')} {r.get('T')} {r.get('title','')}"
                if r.get('next_step'): line += f" | next: {r['next_step']}"
                if r.get('status') == 'STALLED' and r.get('revisit_if'): line += f" | revisit_if: {r['revisit_if']}"
                print(line)
    elif cmd=='journey':
        import journey  # scripts/ on sys.path
        sys.exit(journey.main(sys.argv[2:]))
    elif cmd in ('register','sync','submit','review','status-shared','link-github','shared-check','pool','coverage'):
        import kogaion_sync
        sys.exit(kogaion_sync.main(sys.argv[1:]))
    else:
        print(__doc__); sys.exit(2)
