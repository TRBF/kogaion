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
_DONE = re.compile(r'MATCHES|CORRECT|\bNEW\b|COMPLETE|FAITHFUL|VERIFIED|\bpass\b|LEAN COMPLETE|\bFORMAL\b|reproof', re.I)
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


# --- site export (docs/superpowers/specs/2026-12-04-orrery-visual-design.md) ------

# Statuses whose last ring is still turning on the website.
LIVE_STATUSES = frozenset({'CANDIDATE', 'LITCHECK', 'OPEN', 'IN_PROGRESS', 'UNVERIFIED'})

_DRAW_KIND = {'scout': 'lit', 'litcheck': 'lit', 'novelty': 'lit', 'session': 'break'}
_BEAD_KINDS = frozenset({'lit', 'compute', 'solve', 'verify', 'writeup', 'lean', 'break'})


def draw_kind(kind):
    """Collapse the classifier's kinds to the drawing alphabet: lit, compute, solve, verify, writeup, lean, break, other."""
    k = _DRAW_KIND.get(kind, kind)
    return k if k in _BEAD_KINDS else 'other'


def rings(events, current_status):
    """Group exported events into phases: a new ring at every status change.

    `from` inclusive, `to` exclusive. A status-only promotion at the end (or a problem with no
    events) yields an empty final ring carrying the current status. Every ring is locked except the
    last one of a live problem (LIVE_STATUSES).
    """
    out = []
    for i, e in enumerate(events):
        if out and out[-1]['status'] == e['status']:
            out[-1]['to'] = i + 1
        else:
            out.append({'status': e['status'], 'from': i, 'to': i + 1, 'locked': True})
    if not out or out[-1]['status'] != current_status:
        n = len(events)
        out.append({'status': current_status, 'from': n, 'to': n, 'locked': True})
    if current_status in LIVE_STATUSES:
        out[-1]['locked'] = False
    return out


def export_journey(slug, lines, rec):
    """The website's `journey` object for one problem, from the raw ledger lines.

    Events are the note-bearing lines (one bead each), with `status` the status in force after the
    line and `h` the index of the note in rec['history'] (ledger.load() appends every truthy note
    there, so h counts truthy notes, including whitespace-only ones). A note that classifies as
    `promote` still makes a bead, of kind `other`, whose note is hoverable; only status-only lines
    (no note) produce no event, though their status carries into the next event and the rings.
    """
    events, status, h = [], None, 0
    for l in lines:
        if l.get('slug') != slug: continue
        if l.get('status'): status = l['status']
        note = l.get('note')
        if not note: continue
        if note.strip():
            events.append({'t': l.get('t') or '', 'kind': draw_kind(classify(note)), 'status': status, 'h': h})
        h += 1
    return {'events': events, 'rings': rings(events, rec.get('status')),
            'ladder': parse_ladder(rec.get('verification_level'))}


# --- problems/<slug>/ on disk ---------------------------------------------------

_VERDICT = re.compile(r'fidelity|verdict', re.I)


def _first_verdict_line(path):
    try:
        with open(path, encoding='utf-8', errors='replace') as f:
            for line in f:
                if _VERDICT.search(line):
                    return re.sub(r'^[-*#\s]+', '', line).replace('**', '').strip()[:60]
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
    lean_files = sorted(f for f in os.listdir(lean_dir) if f != '__pycache__') if os.path.isdir(lean_dir) else []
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


# --- glyphs and colour ----------------------------------------------------------

STATUS_GLYPH = {
    'CANDIDATE': '○', 'LITCHECK': '○',
    'OPEN': '◐', 'IN_PROGRESS': '◐',
    'UNVERIFIED': '◑',
    'PARTIAL': '●', 'SOLVED_INFORMAL': '●',
    'SOLVED_FORMAL': '★',
    'STALLED': '✗', 'SKIPPED': '✗', 'REJECTED': '✗', 'POLICY': '✗',
    'ALREADY_SOLVED': '⊘', 'KNOWN_RESULT': '⊘', 'AMBIGUOUS': '⊘',
}
KIND_GLYPH = {'scout': '⌕', 'litcheck': '⌕', 'novelty': '⌕', 'solve': '∑', 'compute': '⚙',
              'verify': '✓', 'writeup': '✎', 'lean': '◇', 'session': '‖', 'other': '·'}
LADDER_GLYPH = {'done': '●', 'partial': '◐', 'none': '○', 'unknown': '?'}

_ANSI = {'dim': '2', 'blue': '34', 'yellow': '33', 'green': '32', 'bgreen': '1;32',
         'red': '31', 'magenta': '35', 'bold': '1', 'cyan': '36'}
STATUS_COLOR = {
    'CANDIDATE': 'dim', 'LITCHECK': 'dim', 'OPEN': 'blue', 'IN_PROGRESS': 'blue',
    'UNVERIFIED': 'yellow', 'PARTIAL': 'green', 'SOLVED_INFORMAL': 'green', 'SOLVED_FORMAL': 'bgreen',
    'STALLED': 'red', 'SKIPPED': 'red', 'REJECTED': 'red', 'POLICY': 'red',
    'ALREADY_SOLVED': 'magenta', 'KNOWN_RESULT': 'magenta', 'AMBIGUOUS': 'magenta',
}
KIND_COLOR = {'verify': 'green', 'lean': 'cyan', 'writeup': 'cyan', 'session': 'dim', 'other': 'dim'}


def paint(text, key, color):
    code = _ANSI.get(STATUS_COLOR.get(key) or KIND_COLOR.get(key) or key)
    if not color or not code: return text
    return f'\x1b[{code}m{text}\x1b[0m'


def status_glyph(status):
    return STATUS_GLYPH.get(status or '', '·')


def kind_glyph(kind, lean=None):
    if kind == 'lean' and lean == 'yes': return '◆'
    return KIND_GLYPH.get(kind, '·')


def row_glyph(ev, lean=None):
    return status_glyph(ev.status) if ev.status else kind_glyph(ev.kind, lean)


def _clip(text, n, full):
    text = text.replace('\n', ' ')
    if full or n <= 0 or len(text) <= n: return text
    return text[:max(n - 1, 0)] + '…'


def _status_width(statuses, floor=10):
    return max([floor] + [len(s) for s in statuses if s])


def _prio(j):
    try: return round(float(j.N) * float(j.T), 2)
    except (TypeError, ValueError): return None


# --- timeline -------------------------------------------------------------------

def render_journey(j, width=80, color=False, full=False):
    out = [paint(j.slug, 'bold', color)]
    head = f"{j.status or '?'}"
    if j.N is not None: head += f" · N={j.N}"
    if j.T is not None: head += f" T={j.T}"
    p = _prio(j)
    if p is not None: head += f" prio={p}"
    src = _clip(j.source, width - len(head) - 2, full) if j.source else ''
    out.append(paint(head, j.status, color) + (f"  {src}" if src else ''))
    out.append('')
    sw = _status_width(e.status for e in j.events)
    last_day = None
    for ev in j.events:
        day, clock = (ev.t[5:10], ev.t[11:16]) if len(ev.t) >= 16 else ('     ', '     ')
        date_col = day if day != last_day else ' ' * 5
        last_day = day
        glyph = row_glyph(ev, j.lean)
        key = ev.status or ev.kind
        status_col = f"{ev.status:<{sw}}" if ev.status else f"{'│':<{sw}}"
        prefix_plain = f"{date_col} {clock}  {glyph}  {status_col} "
        text = _clip(ev.text, width - len(prefix_plain), full)
        if color:
            prefix = f"{date_col} {clock}  {paint(glyph, key, True)}  " + \
                     paint(status_col, key if ev.status else 'dim', True) + ' '
        else:
            prefix = prefix_plain
        out.append(prefix + text)
    out.append('')
    a = j.artifacts
    if a is None:
        out.append(f"ON DISK  (no problems/{j.slug}/ directory)")
        return '\n'.join(out)
    out.append(paint(f"ON DISK  problems/{j.slug}/", 'bold', color))
    rows = [
        ('attempts', f"{len(a.attempts)}   {' '.join(a.attempts)}".rstrip()),
        ('verification', f"{len(a.verifications)}   {' · '.join(v or '(no verdict line)' for _, v in a.verifications)}".rstrip()),
        ('lean', f"{a.lean}  {a.lean_detail}".rstrip()),
        ('writeup', a.writeup or '—'),
        ('compute', f"{len(a.compute_dirs)} dirs   {' '.join(a.compute_dirs)}".rstrip() if a.compute_dirs else '—'),
    ]
    for label, val in rows:
        out.append(_clip(f"  {label:<14} {val}", width, full))
    ladder = '  '.join(f"{r} {LADDER_GLYPH[a.ladder.get(r, 'unknown')]}" for r in RUNGS)
    out.append(f"  LADDER  {ladder}")
    return '\n'.join(out)


# --- overview -------------------------------------------------------------------

def render_overview(journeys, width=80, color=False, show_all=False):
    shown = [j for j in journeys if show_all or len(j.events) > 2]
    hidden = len(journeys) - len(shown)
    out = []
    sw = _status_width(j.status for j in shown)
    for j in shown:
        glyph = status_glyph(j.status)
        status_col = f"{(j.status or '?'):<{sw}}"
        strip = ''.join(row_glyph(e, j.lean) for e in j.events)
        count = f"{len(j.events)} ev"
        slug_w = max(width - (1 + 2 + sw + 1 + 2 + len(strip) + 2 + len(count)), 8)
        slug = j.slug if len(j.slug) <= slug_w else j.slug[:slug_w - 1] + '…'
        plain = f"{glyph}  {status_col} {slug:<{slug_w}}  {strip}  {count}"
        if len(plain) > width:  # long journey: shorten the strip instead of the slug
            keep = max(len(strip) - (len(plain) - width) - 1, 1)
            strip = strip[:keep] + '…'
            plain = f"{glyph}  {status_col} {slug:<{slug_w}}  {strip}  {count}"
        line = plain
        if color:
            line = f"{paint(glyph, j.status, True)}  {paint(status_col, j.status, True)} {slug:<{slug_w}}  {strip}  {count}"
        out.append(line.rstrip())
    if hidden:
        out.append(paint(f"({hidden} single-event problem{'s' if hidden != 1 else ''} hidden; use --all)", 'dim', color))
    return '\n'.join(out)


# --- CLI ------------------------------------------------------------------------

def resolve_slug(query, slugs):
    if query in slugs: return query, []
    pref = [s for s in slugs if s.startswith(query)]
    if len(pref) == 1: return pref[0], []
    if len(pref) > 1: return None, sorted(pref)
    sub = [s for s in slugs if query in s]
    if len(sub) == 1: return sub[0], []
    return None, sorted(sub)


def _use_color(no_color_flag):
    return (not no_color_flag) and sys.stdout.isatty() and not os.environ.get('NO_COLOR')


USAGE = """usage: ledger.py journey [slug-prefix] [--full] [--no-color] [--all]
  no slug      one row per problem with more than two events (--all: every problem)
  slug-prefix  the full timeline of one problem; exact slug, unique prefix, or unique substring
  --full       do not truncate notes to the terminal width
  --no-color   plain output (also honoured: NO_COLOR, or stdout not a TTY)"""


def main(argv):
    import ledger
    flags = {a for a in argv if a.startswith('-')}
    pos = [a for a in argv if not a.startswith('-')]
    unknown = flags - {'--full', '--no-color', '--all', '--help', '-h'}
    if unknown or flags & {'--help', '-h'} or len(pos) > 1:
        print(USAGE); return 0 if flags & {'--help', '-h'} else 2
    if not os.path.exists(ledger.LEDGER):
        print(f"journey: no ledger at {os.path.relpath(ledger.LEDGER, ledger.ROOT)}", file=sys.stderr); return 1
    lines = ledger.load_events()
    recs = ledger.load()
    width = shutil.get_terminal_size((80, 24)).columns
    color = _use_color('--no-color' in flags)
    problems_root = os.path.join(ledger.ROOT, 'problems')
    if not pos:
        js = build_all(lines, recs, problems_root)
        print(render_overview(js, width=width, color=color, show_all='--all' in flags)); return 0
    slug, cands = resolve_slug(pos[0], list(recs))
    if slug is None:
        if cands:
            print(f"journey: '{pos[0]}' matches {len(cands)} problems:")
            for c in cands: print(f"  {c}")
        else:
            print(f"journey: no problem matches '{pos[0]}'")
        return 1
    j = build_journey(slug, lines, recs[slug], os.path.join(problems_root, slug))
    print(render_journey(j, width=width, color=color, full='--full' in flags)); return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
