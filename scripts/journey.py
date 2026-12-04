#!/usr/bin/env python3
"""Journey: one problem's research history as a terminal timeline.

Read-only. Builds a list of typed events from the raw ledger lines and a summary
of problems/<slug>/, then renders them as text. Used by `ledger.py journey`.
"""
import os, re, shutil, subprocess, sys
from dataclasses import dataclass, field

KINDS = ('scout', 'litcheck', 'novelty', 'compute', 'solve', 'verify',
         'promote', 'writeup', 'lean', 'session', 'other')

# Ordered: first match wins. Tested case-insensitively against the first 40 chars.
# A promotion line always opens with the promotion phrase, so it is tested before
# verify (its tail often names the verifier that triggered it); session before lean
# because a shutdown note names the agent it interrupted.
CLASSIFIER = [(re.compile(p, re.I), k) for p, k in [
    (r'discovered by scout|scout flagged|proof written by scout', 'scout'),
    (r'lit-?\s?check', 'litcheck'),
    (r'novelty', 'novelty'),
    (r'promoted to|upgraded to|downgraded to', 'promote'),
    (r'session|ledger bookkeeping|ledger lint|merged from', 'session'),
    (r'computer|computation|gap round|drat-instance|\bsat\b', 'compute'),
    (r'critique|verifier|verification', 'verify'),
    (r'solver|attempt|^\W*round', 'solve'),
    (r'write-?up', 'writeup'),
    (r'\blean\b|formaliz|6\.4', 'lean'),
]]


def classify(note):
    head = (note or '')[:40]
    for rx, kind in CLASSIFIER:
        if rx.search(head):
            return kind
    return 'other'


@dataclass
class Event:
    t: str                 # ISO timestamp from the ledger line
    kind: str              # one of KINDS
    status: 'str | None'   # status set by this line, or None
    text: str


@dataclass
class Artifacts:
    attempts: list = field(default_factory=list)       # attempt basenames without .md
    verifications: list = field(default_factory=list)  # (filename, verdict line)
    lean: str = 'none'                                 # yes | partial | wip | none
    lean_detail: str = ''
    writeup: str = ''                                  # '', 'tex', 'pdf 11 pp · tex'
    compute_dirs: list = field(default_factory=list)
    ladder: dict = field(default_factory=dict)         # {'6.1': 'done', ...}


@dataclass
class Journey:
    slug: str
    status: 'str | None'
    title: str
    N: 'float | None'
    T: 'float | None'
    source: str
    lean: 'str | None'
    events: list
    artifacts: 'Artifacts | None'


# --- verification ladder (ORCHESTRATOR §6.1-6.4) ------------------------------

RUNGS = ('6.1', '6.2', '6.3', '6.4')
_DONE = re.compile(r'MATCHES|CORRECT|\bNEW\b|COMPLETE|FAITHFUL|VERIFIED|\bpass\b|LEAN COMPLETE|\bFORMAL\b', re.I)
_PARTIAL = re.compile(r'PARTIAL|in progress', re.I)
_NONE = re.compile(r'not attempted|not applicable|\bnone\b|no Lean', re.I)


def _grade(segment):
    """none beats everything; 'in progress' beats done; otherwise done beats partial."""
    if not segment: return 'unknown'
    if _NONE.search(segment): return 'none'
    if re.search(r'in progress', segment, re.I): return 'partial'
    if _DONE.search(segment): return 'done'
    if _PARTIAL.search(segment): return 'partial'
    return 'unknown'


def parse_ladder(vl):
    out = {r: 'unknown' for r in RUNGS}
    if not vl: return out
    if vl.lower().startswith('shared ledger:'):
        for p in vl.split(':', 1)[1].split(';'):
            p = p.strip(); low = p.lower()
            if 'lean kernel build pass' in low: out['6.4'] = 'done'
            elif low.startswith('fidelity'): out['6.1'] = _grade(p)
            elif low.startswith('novelty'): out['6.2'] = _grade(p)
        return out
    # Split at each "6.x" marker; the text after a marker belongs to that rung.
    for piece in re.split(r'(?=\b6\.[1-4]\b)', vl):
        m = re.match(r'\s*(6\.[1-4])', piece)
        if m: out[m.group(1)] = _grade(piece[m.end():])
    return out


# --- problems/<slug>/ on disk ---------------------------------------------------

_VERDICT = re.compile(r'fidelity|verdict', re.I)


def _first_verdict_line(path):
    try:
        with open(path, encoding='utf-8', errors='replace') as f:
            for line in f:
                if _VERDICT.search(line):
                    return re.sub(r'^[#\s]+', '', line).replace('**', '').strip()[:60]
    except OSError:
        return '(unreadable)'
    return ''


def _pdf_pages(path):
    if not shutil.which('pdfinfo'): return None
    try:
        out = subprocess.run(['pdfinfo', path], capture_output=True, text=True, timeout=10).stdout
    except (OSError, subprocess.SubprocessError):
        return None
    m = re.search(r'^Pages:\s+(\d+)', out, re.M)
    return int(m.group(1)) if m else None


def read_artifacts(problem_dir, rec):
    if not os.path.isdir(problem_dir): return None
    a = Artifacts()
    att = os.path.join(problem_dir, 'attempts')
    if os.path.isdir(att):
        a.attempts = sorted(f[:-3] for f in os.listdir(att) if f.endswith('.md'))
    for f in sorted(os.listdir(problem_dir)):
        if f.startswith('verification') and f.endswith('.md'):
            a.verifications.append((f, _first_verdict_line(os.path.join(problem_dir, f))))
    lean_dir = os.path.join(problem_dir, 'lean')
    lean_files = sorted(os.listdir(lean_dir)) if os.path.isdir(lean_dir) else []
    manifest = os.path.join(lean_dir, 'MANIFEST.json')
    if rec.get('lean') in ('yes', 'partial', 'none'):
        a.lean = rec['lean']
    elif any(f.endswith('.lean') for f in lean_files) and os.path.exists(manifest):
        a.lean = 'yes'
    elif lean_files:
        a.lean = 'wip'
    if os.path.exists(manifest):
        try:
            import json
            a.lean_detail = ', '.join(json.load(open(manifest)).get('theorems', []))
        except (OSError, ValueError):
            a.lean_detail = ''
    if not a.lean_detail and lean_files:
        a.lean_detail = ' '.join(lean_files)
    parts = []
    pdf = os.path.join(problem_dir, 'writeup.pdf')
    if os.path.exists(pdf):
        n = _pdf_pages(pdf)
        parts.append(f'pdf {n} pp' if n else 'pdf')
    if os.path.exists(os.path.join(problem_dir, 'writeup.tex')):
        parts.append('tex')
    a.writeup = ' · '.join(parts)
    comp = os.path.join(problem_dir, 'compute')
    if os.path.isdir(comp):
        a.compute_dirs += sorted(d for d in os.listdir(comp) if os.path.isdir(os.path.join(comp, d)))
    a.compute_dirs += sorted(d for d in os.listdir(problem_dir)
                             if d.startswith('verif') and os.path.isdir(os.path.join(problem_dir, d)))
    a.ladder = parse_ladder(rec.get('verification_level'))
    return a


# --- builder --------------------------------------------------------------------

def build_journey(slug, lines, rec, problem_dir):
    events, prev = [], None
    for l in lines:
        if l.get('slug') != slug: continue
        status, note = l.get('status'), (l.get('note') or '').strip()
        if note:
            kind = classify(note)
            text = note
            if kind == 'scout' and note.lower().startswith('discovered by scout'):
                text = l.get('source_short') or rec.get('source_short') or note
            events.append(Event(l.get('t') or '', kind, status, text))
        elif status and status != prev:
            # status-only line: a promotion; identical re-upserts are bookkeeping, not events
            events.append(Event(l.get('t') or '', 'promote', status, status))
        if status: prev = status
    return Journey(slug=slug, status=rec.get('status'), title=rec.get('title') or slug,
                   N=rec.get('N'), T=rec.get('T'), source=rec.get('source_short') or '',
                   lean=rec.get('lean'), events=events,
                   artifacts=read_artifacts(problem_dir, rec))


def build_all(lines, recs, problems_root):
    import ledger
    order = {s: i for i, s in enumerate(ledger.ORDER)}
    js = [build_journey(s, lines, r, os.path.join(problems_root, s)) for s, r in recs.items()]
    js.sort(key=lambda j: (order.get(j.status, 99), j.slug))
    return js
