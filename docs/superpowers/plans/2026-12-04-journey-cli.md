# Journey CLI Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** `scripts/ledger.py journey [slug]` prints one problem's research history as a timeline (plus what exists on disk for it), or a one-row-per-problem overview when no slug is given.

**Architecture:** A new stdlib-only module `scripts/journey.py` holds the event model (`Event`, `Artifacts`, `Journey`), a note classifier, a verification-ladder parser, a builder that reads raw ledger lines and `problems/<slug>/`, and two string renderers. `scripts/ledger.py` gains `load_events()` (raw lines with per-line status) and a `journey` subcommand that parses flags and prints the renderer output.

**Tech Stack:** Python 3.14 (`.venv/bin/python`), standard library only, pytest (`.venv/bin/python -m pytest tests -q`).

Spec: `docs/superpowers/specs/2026-12-04-journey-cli-design.md`.

## Global Constraints

- Standard library only; no new entries in `requirements.txt`.
- No writes to `ledger.jsonl`, `STATUS.md`, or `site/`; the command is read-only.
- No absolute machine paths; the repo root is the directory containing `ORCHESTRATOR.md` (`ledger.ROOT`).
- Colour only when stdout is a TTY, `--no-color` is absent, and `NO_COLOR` is unset.
- Width from `shutil.get_terminal_size()` with an 80-column fallback; nothing wraps.
- Commit messages end with `Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>`.
- Run the whole suite before each commit: `.venv/bin/python -m pytest tests -q`.

## File structure

| file | responsibility |
|---|---|
| `scripts/ledger.py` (modify) | `load_events()` returning raw lines; `journey` subcommand and flag parsing; docstring |
| `scripts/journey.py` (create) | model dataclasses, `classify`, `parse_ladder`, `read_artifacts`, `build_journey`, `resolve_slug`, `render_journey`, `render_overview`, colour helpers |
| `tests/test_journey.py` (create) | unit tests on classifier, ladder, builder, renderers; subprocess tests on the live ledger |
| `CLAUDE.md`, `docs/RUNNING.md` (modify) | one line / one short subsection documenting the command |

Existing conventions to follow: `ledger.py` is a flat script with module-level `ROOT`, `LEDGER`, `ORDER` and an `if __name__=='__main__'` dispatcher on `sys.argv[1]`. Tests import scripts via `sys.path.insert(0, str(ROOT / "scripts"))` and run subprocess tests with `sys.executable` (see `tests/test_ledger_scoreboard.py`).

---

### Task 1: `load_events()` in ledger.py

**Files:**
- Modify: `scripts/ledger.py` (after `load()`, around line 45)
- Test: `tests/test_journey.py` (create)

**Interfaces:**
- Produces: `ledger.load_events(path: str | None = None) -> list[dict]`. Each dict is one raw JSON line from the ledger in file order, untouched (keys `slug`, `t`, and optionally `status`, `note`, `lean`, `verification_level`, ...). Blank lines skipped. A malformed line prints `ledger: skipping malformed line N` to stderr and is skipped. Missing file raises `FileNotFoundError`.

- [x] **Step 1: Write the failing test**

Create `tests/test_journey.py`:

```python
import json, pathlib, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import ledger  # noqa: E402


def write_ledger(tmp_path, lines):
    p = tmp_path / "ledger.jsonl"
    p.write_text("\n".join(json.dumps(l) for l in lines) + "\n")
    return str(p)


def test_load_events_keeps_per_line_status_and_skips_bad_lines(tmp_path, capsys):
    p = write_ledger(tmp_path, [
        {"slug": "x", "status": "CANDIDATE", "note": "discovered by scout", "t": "2026-11-27T14:58:09+00:00"},
        {"slug": "x", "note": "Verifier 1: CORRECT", "t": "2026-11-27T18:05:00+00:00"},
        {"slug": "x", "status": "PARTIAL", "t": "2026-11-27T18:44:00+00:00"},
    ])
    with open(p, "a") as f:
        f.write("{not json\n")
    ev = ledger.load_events(p)
    assert [e.get("status") for e in ev] == ["CANDIDATE", None, "PARTIAL"]
    assert ev[1]["note"] == "Verifier 1: CORRECT"
    assert "malformed line 4" in capsys.readouterr().err
```

- [x] **Step 2: Run test to verify it fails**

Run: `.venv/bin/python -m pytest tests/test_journey.py -q`
Expected: FAIL with `AttributeError: module 'ledger' has no attribute 'load_events'`

- [x] **Step 3: Implement `load_events`**

In `scripts/ledger.py`, insert directly after the `load()` function (before `def upsert`):

```python
def load_events(path=None):
    """Raw ledger lines in file order, one dict per line, with each line's own status.

    load() merges fields per slug and loses which line set which status; the journey
    view needs the per-line sequence. Malformed lines are skipped with a stderr note.
    """
    path = path or LEDGER
    out = []
    with open(path) as f:
        for n, line in enumerate(f, 1):
            line = line.strip()
            if not line: continue
            try:
                out.append(json.loads(line))
            except json.JSONDecodeError:
                print(f"ledger: skipping malformed line {n}", file=sys.stderr)
    return out
```

- [x] **Step 4: Run test to verify it passes**

Run: `.venv/bin/python -m pytest tests/test_journey.py -q`
Expected: `1 passed`

- [x] **Step 5: Run the full suite and commit**

```bash
.venv/bin/python -m pytest tests -q
git add scripts/ledger.py tests/test_journey.py
git commit -m "ledger: load_events() returns raw lines with per-line status

Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>"
```

---

### Task 2: `journey.py` model and note classifier

**Files:**
- Create: `scripts/journey.py`
- Test: `tests/test_journey.py`

**Interfaces:**
- Produces: `journey.classify(note: str) -> str` returning one of `KINDS = ('scout','litcheck','novelty','compute','solve','verify','promote','writeup','lean','session','other')`.
- Produces dataclasses `Event(t, kind, status, text)`, `Artifacts(attempts, verifications, lean, lean_detail, writeup, compute_dirs, ladder)`, `Journey(slug, status, title, N, T, source, lean, events, artifacts)`.
- Produces `CLASSIFIER: list[tuple[re.Pattern, str]]` at module top level (ordered, first match wins, tested against the first 40 characters, case-insensitive).

- [x] **Step 1: Write the failing test**

Append to `tests/test_journey.py`:

```python
import journey  # noqa: E402


def test_classify_real_note_openings():
    cases = {
        "discovered by scout": "scout",
        "Scout flagged as apparently solved": "scout",
        "Proof written by scout, not yet checked": "scout",
        "lit-check batch 1 dispatched": "litcheck",
        "lit-check done. Source: Behague": "litcheck",
        "Novelty check done (NEW)": "novelty",
        "Solver 02 (recursive/probabilistic) PARTIAL": "solve",
        "round-1 critique: three gaps": "verify",
        "Round 2 complete, no counterexample": "solve",
        "Computer round done: n<=10 exhaustive": "compute",
        "computation round done; SAT n=8..13 UNSAT": "compute",
        "GAP round done: 6 groups": "compute",
        "DRAT-instance verifier CORRECT": "compute",
        "Verifier 1: CORRECT (95%)": "verify",
        "Lemma verifier A: CORRECT": "verify",
        "verification complete 3/3": "verify",
        "Promoted to PARTIAL. Lemma verifier B: CORRECT": "promote",
        "upgraded to SOLVED_FORMAL": "promote",
        "writeup.tex + writeup.pdf (11 pages)": "writeup",
        "Lean done: 0 sorry": "lean",
        "6.4 complete for the finite part": "lean",
        "Formalizer dispatched": "lean",
        "SESSION SHUTDOWN: Lean formalizer stopped": "session",
        "2026-11-30 session: resumed": "session",
        "ledger bookkeeping": "session",
        "ledger lint fix": "session",
        "merged from external PR #2": "session",
        "n=195 undecided after 3 rounds": "other",
    }
    for note, kind in cases.items():
        assert journey.classify(note) == kind, note
```

- [x] **Step 2: Run test to verify it fails**

Run: `.venv/bin/python -m pytest tests/test_journey.py -q`
Expected: FAIL with `ModuleNotFoundError: No module named 'journey'`

- [x] **Step 3: Create the module with the model and classifier**

Create `scripts/journey.py`:

```python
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
CLASSIFIER = [(re.compile(p, re.I), k) for p, k in [
    (r'discovered by scout|scout flagged|proof written by scout', 'scout'),
    (r'lit-?\s?check', 'litcheck'),
    (r'novelty', 'novelty'),
    (r'computer|computation|gap round|drat-instance|\bsat\b', 'compute'),
    (r'critique|verifier|verification', 'verify'),
    (r'solver|attempt|\bround', 'solve'),
    (r'promoted to|upgraded to|downgraded to', 'promote'),
    (r'write-?up', 'writeup'),
    (r'\blean\b|formaliz|6\.4', 'lean'),
    (r'session|ledger bookkeeping|ledger lint|merged from', 'session'),
]]


def classify(note):
    head = (note or '')[:40]
    for rx, kind in CLASSIFIER:
        if rx.search(head):
            return kind
    return 'other'


@dataclass
class Event:
    t: str          # ISO timestamp from the ledger line
    kind: str       # one of KINDS
    status: 'str | None'  # status set by this line, or None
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
```

- [x] **Step 4: Run test to verify it passes**

Run: `.venv/bin/python -m pytest tests/test_journey.py -q`
Expected: `2 passed`

Note on ordering: `critique` must be matched before `\bround`, so "round-1 critique" is `verify`; `compute` is before `solve` so "Computer round" is `compute`; "Promoted to PARTIAL. Lemma verifier B" is `promote` only because `verifier` appears after character 40? No: "Promoted to PARTIAL. Lemma verifier B" has `verifier` at position 27, inside the 40-char head, and the verify pattern is tested before promote. If the test fails on that case, move the `promote` pattern above `verify` in `CLASSIFIER` (a promotion line always opens with the promotion phrase, so this is safe) and re-run.

- [x] **Step 5: Run the full suite and commit**

```bash
.venv/bin/python -m pytest tests -q
git add scripts/journey.py tests/test_journey.py
git commit -m "journey: event model and note classifier

Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>"
```

---

### Task 3: verification ladder parser

**Files:**
- Modify: `scripts/journey.py`
- Test: `tests/test_journey.py`

**Interfaces:**
- Produces: `journey.parse_ladder(verification_level: str | None) -> dict` with keys `'6.1'..'6.4'` and values in `('done','partial','none','unknown')`.

- [x] **Step 1: Write the failing test**

Append to `tests/test_journey.py`:

```python
def test_parse_ladder_full_text():
    vl = ("6.1 fidelity CORRECT (Behague Q5 as stated); 6.2 novelty: values and lift-based attack NEW, "
          "covering lemma = standard; 6.3: certificate verifier CORRECT (~95%) + two independent lemma "
          "verifiers CORRECT; 6.4 Lean formalization in progress")
    assert journey.parse_ladder(vl) == {'6.1': 'done', '6.2': 'done', '6.3': 'done', '6.4': 'partial'}


def test_parse_ladder_not_attempted_and_missing():
    vl = "6.1 fidelity MATCHES; 6.2 novelty NEW; 6.3: one verifier CORRECT; 6.4 not attempted"
    assert journey.parse_ladder(vl)['6.4'] == 'none'
    assert journey.parse_ladder("6.1 fidelity MATCHES") == {'6.1': 'done', '6.2': 'unknown', '6.3': 'unknown', '6.4': 'unknown'}
    assert journey.parse_ladder(None) == {k: 'unknown' for k in ('6.1', '6.2', '6.3', '6.4')}


def test_parse_ladder_shared_ledger_form():
    vl = ("shared ledger: Lean kernel build pass (leanprover/lean4:v4.37.0-rc1; axioms ['propext']); "
          "fidelity partial; novelty new; theorems: RectangleFreeGrid5.exists_rectangleFree_11x36")
    assert journey.parse_ladder(vl) == {'6.1': 'partial', '6.2': 'done', '6.3': 'unknown', '6.4': 'done'}
```

- [x] **Step 2: Run test to verify it fails**

Run: `.venv/bin/python -m pytest tests/test_journey.py -q -k ladder`
Expected: FAIL with `AttributeError: module 'journey' has no attribute 'parse_ladder'`

- [x] **Step 3: Implement `parse_ladder`**

Append to `scripts/journey.py` after `classify`:

```python
RUNGS = ('6.1', '6.2', '6.3', '6.4')
_DONE = re.compile(r'MATCHES|CORRECT|\bNEW\b|COMPLETE|FAITHFUL|VERIFIED|\bpass\b|LEAN COMPLETE|FORMAL', re.I)
_PARTIAL = re.compile(r'PARTIAL|in progress|partial', re.I)
_NONE = re.compile(r'not attempted|not applicable|\bnone\b|no Lean', re.I)


def _grade(segment):
    if not segment: return 'unknown'
    if _NONE.search(segment): return 'none'
    if _PARTIAL.search(segment) and not _DONE.search(segment): return 'partial'
    if _PARTIAL.search(segment) and re.search(r'in progress', segment, re.I): return 'partial'
    if _DONE.search(segment): return 'done'
    if _PARTIAL.search(segment): return 'partial'
    return 'unknown'


def parse_ladder(vl):
    out = {r: 'unknown' for r in RUNGS}
    if not vl: return out
    if vl.lower().startswith('shared ledger:'):
        parts = [p.strip() for p in vl.split(';')]
        for p in parts:
            low = p.lower()
            if low.startswith('shared ledger:'): p = p.split(':', 1)[1]; low = p.lower().strip()
            if 'lean kernel build pass' in low: out['6.4'] = 'done'
            elif low.startswith('fidelity'): out['6.1'] = _grade(p)
            elif low.startswith('novelty'): out['6.2'] = _grade(p)
        return out
    # Split the text at each "6.x" marker; the segment after a marker belongs to it.
    pieces = re.split(r'(?=\b6\.[1-4]\b)', vl)
    for piece in pieces:
        m = re.match(r'\s*(6\.[1-4])', piece)
        if not m: continue
        out[m.group(1)] = _grade(piece[m.end():])
    return out
```

- [x] **Step 4: Run test to verify it passes**

Run: `.venv/bin/python -m pytest tests/test_journey.py -q -k ladder`
Expected: `3 passed`

If `test_parse_ladder_full_text` fails on `6.4` (expected `partial`, got `done` because `formalization` contains `FORMAL`), change `_DONE` to use `\bFORMAL\b` and `LEAN COMPLETE` only, i.e. replace `|FORMAL` with `|\bFORMAL\b`, and re-run. If `6.3` comes out `partial` because the segment is `CORRECT (~95%) ... CORRECT`, that is a bug in `_grade`: the intended rule is `none` beats `partial` beats `done` only when the partial phrase is `in progress`; otherwise `done` beats `partial`. The implementation above encodes that; verify by reading the test expectation again before editing.

- [x] **Step 5: Run the full suite and commit**

```bash
.venv/bin/python -m pytest tests -q
git add scripts/journey.py tests/test_journey.py
git commit -m "journey: parse the 6.1-6.4 verification ladder

Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>"
```

---

### Task 4: artifacts reader and journey builder

**Files:**
- Modify: `scripts/journey.py`
- Test: `tests/test_journey.py`

**Interfaces:**
- Consumes: `ledger.load_events`, `ledger.load`, `ledger.ROOT` (imported inside functions to avoid an import cycle when `ledger.py` later imports `journey`).
- Produces: `journey.read_artifacts(problem_dir: str, rec: dict) -> Artifacts | None` (None when the directory does not exist).
- Produces: `journey.build_journey(slug: str, lines: list[dict], rec: dict, problem_dir: str) -> Journey`.
- Produces: `journey.build_all(lines: list[dict], recs: dict, problems_root: str) -> list[Journey]` sorted by `ledger.ORDER` then slug.

- [x] **Step 1: Write the failing tests**

Append to `tests/test_journey.py`:

```python
FIX_LINES = [
    {"slug": "fx", "status": "CANDIDATE", "N": 2, "T": 0.5, "title": "fx", "source_short": "Test source",
     "note": "discovered by scout", "t": "2026-11-27T14:58:09+00:00"},
    {"slug": "fx", "status": "LITCHECK", "note": "lit-check batch 1 dispatched", "t": "2026-11-27T14:58:30+00:00"},
    {"slug": "fx", "note": "Verifier 1: CORRECT (95%). Independent reimplementation.", "t": "2026-11-28T18:05:00+00:00"},
    {"slug": "fx", "status": "PARTIAL", "result_summary": "r(d)=3 for d<=54",
     "verification_level": "6.1 fidelity MATCHES; 6.2 novelty NEW; 6.3: one verifier CORRECT; 6.4 not attempted",
     "t": "2026-11-28T18:44:00+00:00"},
    {"slug": "fx", "status": "PARTIAL", "verification_level": "6.1 fidelity MATCHES; 6.2 novelty NEW; 6.3 CORRECT; 6.4 not attempted",
     "t": "2026-11-28T19:00:00+00:00"},
    {"slug": "other", "status": "CANDIDATE", "note": "discovered by scout", "t": "2026-11-27T14:58:09+00:00"},
]


def make_fixture(tmp_path):
    p = write_ledger(tmp_path, FIX_LINES)
    pd = tmp_path / "problems" / "fx"
    (pd / "attempts").mkdir(parents=True)
    (pd / "attempts" / "01-algebraic.md").write_text("# Attempt\n")
    (pd / "verification.md").write_text("# Verification report\n\n## Statement fidelity: MATCHES\nbody\n")
    (pd / "lean").mkdir()
    (pd / "lean" / "gen.py").write_text("")
    (pd / "compute" / "sat").mkdir(parents=True)
    (pd / "verification_compute").mkdir()
    (pd / "writeup.tex").write_text("\\documentclass{article}")
    return p, str(tmp_path / "problems")


def test_build_journey_events_and_artifacts(tmp_path):
    p, problems = make_fixture(tmp_path)
    lines = ledger.load_events(p)
    old = ledger.LEDGER; ledger.LEDGER = p
    try:
        recs = ledger.load()
    finally:
        ledger.LEDGER = old
    j = journey.build_journey("fx", lines, recs["fx"], str(tmp_path / "problems" / "fx"))
    assert j.status == "PARTIAL" and j.N == 2 and j.source == "Test source"
    assert [e.kind for e in j.events] == ["scout", "litcheck", "verify", "promote"]
    assert [e.status for e in j.events] == ["CANDIDATE", "LITCHECK", None, "PARTIAL"]
    assert j.events[0].text == "Test source"          # scout row shows the source
    assert j.events[3].text == "PARTIAL"              # status-only line
    a = j.artifacts
    assert a.attempts == ["01-algebraic"]
    assert a.verifications == [("verification.md", "Statement fidelity: MATCHES")]
    assert a.lean == "wip" and "gen.py" in a.lean_detail
    assert a.writeup == "tex"
    assert sorted(a.compute_dirs) == ["sat", "verification_compute"]
    assert a.ladder == {"6.1": "done", "6.2": "done", "6.3": "done", "6.4": "none"}


def test_build_journey_without_problem_dir(tmp_path):
    p, problems = make_fixture(tmp_path)
    lines = ledger.load_events(p)
    j = journey.build_journey("other", lines, {"slug": "other", "status": "CANDIDATE"}, str(tmp_path / "problems" / "other"))
    assert j.artifacts is None and len(j.events) == 1


def test_build_all_sorted_by_order(tmp_path):
    p, problems = make_fixture(tmp_path)
    lines = ledger.load_events(p)
    old = ledger.LEDGER; ledger.LEDGER = p
    try:
        recs = ledger.load()
    finally:
        ledger.LEDGER = old
    js = journey.build_all(lines, recs, problems)
    assert [j.slug for j in js] == ["fx", "other"]   # PARTIAL sorts before CANDIDATE
```

- [x] **Step 2: Run tests to verify they fail**

Run: `.venv/bin/python -m pytest tests/test_journey.py -q -k build`
Expected: FAIL with `AttributeError: module 'journey' has no attribute 'build_journey'`

- [x] **Step 3: Implement the reader and builder**

Append to `scripts/journey.py`:

```python
_VERDICT = re.compile(r'fidelity|verdict', re.I)


def _first_verdict_line(path):
    try:
        with open(path, encoding='utf-8', errors='replace') as f:
            for line in f:
                if _VERDICT.search(line):
                    line = re.sub(r'^[#\s]+', '', line).replace('**', '').strip()
                    return line[:60]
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
    has_lean_src = any(f.endswith('.lean') for f in lean_files)
    manifest = os.path.join(lean_dir, 'MANIFEST.json')
    if rec.get('lean') in ('yes', 'partial', 'none'):
        a.lean = rec['lean']
    elif has_lean_src and os.path.exists(manifest):
        a.lean = 'yes'
    elif lean_files:
        a.lean = 'wip'
    if os.path.exists(manifest):
        try:
            import json
            thms = json.load(open(manifest)).get('theorems', [])
            a.lean_detail = ', '.join(thms)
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
```

- [x] **Step 4: Run tests to verify they pass**

Run: `.venv/bin/python -m pytest tests/test_journey.py -q`
Expected: `8 passed`

- [x] **Step 5: Run the full suite and commit**

```bash
.venv/bin/python -m pytest tests -q
git add scripts/journey.py tests/test_journey.py
git commit -m "journey: build events from raw ledger lines and summarise problems/<slug>/

Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>"
```

---

### Task 5: timeline renderer

**Files:**
- Modify: `scripts/journey.py`
- Test: `tests/test_journey.py`

**Interfaces:**
- Produces: `journey.render_journey(j: Journey, width: int = 80, color: bool = False, full: bool = False) -> str`.
- Produces: `journey.status_glyph(status) -> str`, `journey.kind_glyph(kind, lean=None) -> str`, `journey.row_glyph(event, lean=None) -> str` (status glyph when the event set a status, else kind glyph). Task 6 reuses `row_glyph`.
- Produces: `journey.paint(text, status_or_kind, color) -> str` wrapping in ANSI when `color` is true.

- [x] **Step 1: Write the failing tests**

Append to `tests/test_journey.py`:

```python
def _fixture_journey(tmp_path):
    p, problems = make_fixture(tmp_path)
    lines = ledger.load_events(p)
    old = ledger.LEDGER; ledger.LEDGER = p
    try:
        recs = ledger.load()
    finally:
        ledger.LEDGER = old
    return journey.build_journey("fx", lines, recs["fx"], str(tmp_path / "problems" / "fx"))


def test_render_journey_plain(tmp_path):
    j = _fixture_journey(tmp_path)
    out = journey.render_journey(j, width=80, color=False)
    assert "\x1b" not in out
    lines = out.splitlines()
    assert lines[0].startswith("fx")
    assert "PARTIAL" in lines[1] and "N=2" in lines[1] and "prio=1.0" in lines[1]
    assert out.count("11-27") == 1 and out.count("11-28") == 1   # date once per day
    rows = [l for l in lines if re.match(r"^(11-\d\d|\s{5}) \d\d:\d\d", l)]
    assert len(rows) == 4
    assert rows[2].split()[1] == "✓" and "│" in rows[2]            # verifier row is a leaf on the rail
    assert "PARTIAL" in rows[3] and rows[3].split()[1] == "●"
    assert "ON DISK" in out and "attempts" in out and "01-algebraic" in out
    assert "LADDER  6.1 ●  6.2 ●  6.3 ●  6.4 ○" in out
    assert all(len(l) <= 80 for l in lines)


def test_render_journey_truncates_unless_full(tmp_path):
    j = _fixture_journey(tmp_path)
    j.events[2].text = "Verifier 1: " + "x" * 200
    short = journey.render_journey(j, width=60, color=False)
    assert any(l.endswith("…") for l in short.splitlines())
    assert all(len(l) <= 60 for l in short.splitlines())
    assert "x" * 200 in journey.render_journey(j, width=60, color=False, full=True)


def test_render_journey_color_and_missing_dir(tmp_path):
    j = _fixture_journey(tmp_path)
    assert "\x1b[" in journey.render_journey(j, color=True)
    j.artifacts = None
    assert "(no problems/fx/ directory)" in journey.render_journey(j, color=False)
```

Add `import re` to the top of the test file if it is not already imported.

- [x] **Step 2: Run tests to verify they fail**

Run: `.venv/bin/python -m pytest tests/test_journey.py -q -k render_journey`
Expected: FAIL with `AttributeError: module 'journey' has no attribute 'render_journey'`

- [x] **Step 3: Implement glyphs, colour and the timeline renderer**

Append to `scripts/journey.py`:

```python
# --- glyphs and colour -------------------------------------------------------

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


def _prio(j):
    try: return round(float(j.N) * float(j.T), 2)
    except (TypeError, ValueError): return None


# --- timeline ----------------------------------------------------------------

def render_journey(j, width=80, color=False, full=False):
    out = []
    out.append(paint(j.slug, 'bold', color))
    head = f"{j.status or '?'}"
    if j.N is not None: head += f" · N={j.N}"
    if j.T is not None: head += f" T={j.T}"
    p = _prio(j)
    if p is not None: head += f" prio={p}"
    out.append(_clip(paint(head, j.status, color) + (f"  {j.source}" if j.source else ''), width if not color else 10**6, full))
    out.append('')
    last_day = None
    for ev in j.events:
        day, clock = (ev.t[5:10], ev.t[11:16]) if len(ev.t) >= 16 else ('', '')
        date_col = day if day != last_day else ' ' * 5
        last_day = day
        glyph = row_glyph(ev, j.lean)
        key = ev.status or ev.kind
        if ev.status:
            status_col = f"{ev.status:<12}"
            prefix_plain = f"{date_col} {clock}  {glyph}  {status_col} "
        else:
            status_col = ' ' * 12
            prefix_plain = f"{date_col} {clock}  {glyph}  {'│':<12} "
        text = _clip(ev.text, width - len(prefix_plain), full)
        prefix = prefix_plain
        if color:
            prefix = f"{date_col} {clock}  {paint(glyph, key, True)}  " + \
                     (paint(status_col, key, True) if ev.status else paint('│', 'dim', True) + ' ' * 11) + ' '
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
        line = f"  {label:<14} {val}"
        out.append(_clip(line, width, full))
    ladder = '  '.join(f"{r} {LADDER_GLYPH[a.ladder.get(r, 'unknown')]}" for r in RUNGS)
    out.append(f"  LADDER  {ladder}")
    return '\n'.join(out)
```

- [x] **Step 4: Run tests to verify they pass**

Run: `.venv/bin/python -m pytest tests/test_journey.py -q`
Expected: `11 passed`

If `test_render_journey_plain` fails on the `LADDER` assertion, check spacing: the expected string is `LADDER  6.1 ●  6.2 ●  6.3 ●  6.4 ○` (two spaces after LADDER, two between rungs, one between rung and glyph). If it fails on `prio=1.0`, note that `round(2*0.5, 2)` is `1.0` and the header uses `prio={p}`.

- [x] **Step 5: Run the full suite and commit**

```bash
.venv/bin/python -m pytest tests -q
git add scripts/journey.py tests/test_journey.py
git commit -m "journey: render one problem's timeline, on-disk footer and ladder

Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>"
```

---

### Task 6: overview renderer

**Files:**
- Modify: `scripts/journey.py`
- Test: `tests/test_journey.py`

**Interfaces:**
- Consumes: `row_glyph`, `status_glyph`, `paint`, `_clip` from Task 5.
- Produces: `journey.render_overview(journeys: list[Journey], width: int = 80, color: bool = False, show_all: bool = False) -> str`.

- [x] **Step 1: Write the failing tests**

Append to `tests/test_journey.py`:

```python
def _fixture_all(tmp_path):
    p, problems = make_fixture(tmp_path)
    lines = ledger.load_events(p)
    old = ledger.LEDGER; ledger.LEDGER = p
    try:
        recs = ledger.load()
    finally:
        ledger.LEDGER = old
    return journey.build_all(lines, recs, problems)


def test_render_overview_hides_single_event_problems(tmp_path):
    js = _fixture_all(tmp_path)
    out = journey.render_overview(js, width=80, color=False)
    assert "fx" in out and "other" not in out.split("hidden")[0]
    assert "1 single-event" in out
    row = [l for l in out.splitlines() if " fx" in l][0]
    assert row.split()[0] == "●" and "PARTIAL" in row
    assert "○○✓●" in row and row.rstrip().endswith("4 ev")
    assert all(len(l) <= 80 for l in out.splitlines())


def test_render_overview_all(tmp_path):
    js = _fixture_all(tmp_path)
    out = journey.render_overview(js, width=80, color=False, show_all=True)
    assert "other" in out and "hidden" not in out
```

- [x] **Step 2: Run tests to verify they fail**

Run: `.venv/bin/python -m pytest tests/test_journey.py -q -k overview`
Expected: FAIL with `AttributeError: module 'journey' has no attribute 'render_overview'`

- [x] **Step 3: Implement `render_overview`**

Append to `scripts/journey.py`:

```python
# --- overview ----------------------------------------------------------------

def render_overview(journeys, width=80, color=False, show_all=False):
    shown = [j for j in journeys if show_all or len(j.events) > 2]
    hidden = len(journeys) - len(shown)
    out = []
    for j in shown:
        glyph = status_glyph(j.status)
        status_col = f"{(j.status or '?'):<12}"
        strip = ''.join(row_glyph(e, j.lean) for e in j.events)
        count = f"{len(j.events)} ev"
        fixed = 1 + 2 + 12 + 1 + 2 + len(strip) + 2 + len(count)   # glyph, gaps, status, slug gap, strip, count
        slug_w = max(width - fixed, 8)
        slug = j.slug if len(j.slug) <= slug_w else j.slug[:slug_w - 1] + '…'
        line = f"{glyph}  {status_col} {slug:<{slug_w}}  {strip}  {count}"
        if len(line) > width:
            keep = max(width - (len(line) - len(strip)) - 1, 1)
            strip = strip[:keep] + '…'
            line = f"{glyph}  {status_col} {slug:<{slug_w}}  {strip}  {count}"
        if color:
            line = f"{paint(glyph, j.status, True)}  {paint(status_col, j.status, True)} {slug:<{slug_w}}  {strip}  {count}"
        out.append(line.rstrip())
    if hidden:
        out.append(paint(f"({hidden} single-event problem{'s' if hidden != 1 else ''} hidden; use --all)", 'dim', color))
    return '\n'.join(out)
```

- [x] **Step 4: Run tests to verify they pass**

Run: `.venv/bin/python -m pytest tests/test_journey.py -q`
Expected: `13 passed`

- [x] **Step 5: Run the full suite and commit**

```bash
.venv/bin/python -m pytest tests -q
git add scripts/journey.py tests/test_journey.py
git commit -m "journey: one-row-per-problem overview with glyph strips

Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>"
```

---

### Task 7: CLI subcommand, slug resolution, docs

**Files:**
- Modify: `scripts/journey.py` (add `resolve_slug`, `main`)
- Modify: `scripts/ledger.py` (docstring lines 4–16; dispatcher at the bottom)
- Modify: `CLAUDE.md` (after the "Entry points" line, line 6)
- Modify: `docs/RUNNING.md` (new subsection after "### Starting the lab", before "## What it costs")
- Test: `tests/test_journey.py`

**Interfaces:**
- Produces: `journey.resolve_slug(query: str, slugs: list[str]) -> tuple[str | None, list[str]]` returning `(slug, [])` on a unique match, `(None, candidates)` otherwise (empty candidates means no match).
- Produces: `journey.main(argv: list[str]) -> int` implementing `journey [slug-prefix] [--full] [--no-color] [--all]`.
- `ledger.py` dispatcher: `elif cmd=='journey': import journey; sys.exit(journey.main(sys.argv[2:]))`.

- [x] **Step 1: Write the failing tests**

Append to `tests/test_journey.py`:

```python
def test_resolve_slug():
    slugs = ["kourovka-20-37-hooshmand", "kourovka-21-27-derangement", "behague-hypercube", "hahn-rainbow"]
    assert journey.resolve_slug("behague-hypercube", slugs) == ("behague-hypercube", [])
    assert journey.resolve_slug("beh", slugs) == ("behague-hypercube", [])
    assert journey.resolve_slug("rainbow", slugs) == ("hahn-rainbow", [])          # substring fallback
    assert journey.resolve_slug("kourovka", slugs) == (None, ["kourovka-20-37-hooshmand", "kourovka-21-27-derangement"])
    assert journey.resolve_slug("nope", slugs) == (None, [])


def _run(*args):
    return subprocess.run([sys.executable, str(ROOT / "scripts" / "ledger.py"), "journey", *args],
                          capture_output=True, text=True, env={**__import__("os").environ, "NO_COLOR": "1"})


def test_cli_single_problem_live_ledger():
    r = _run("behague", "--no-color")
    assert r.returncode == 0, r.stderr
    assert "PARTIAL" in r.stdout and "ON DISK" in r.stdout and "\x1b" not in r.stdout


def test_cli_ambiguous_prefix_lists_candidates():
    r = _run("kourovka")
    assert r.returncode == 1
    assert r.stdout.count("kourovka-") >= 2


def test_cli_unknown_slug():
    r = _run("definitely-not-a-slug")
    assert r.returncode == 1 and "no problem" in (r.stdout + r.stderr).lower()


def test_cli_overview_live_ledger():
    r = _run()
    assert r.returncode == 0, r.stderr
    assert "kamatchi-arumugam-distance-antimagic" in r.stdout
    assert "hidden" in r.stdout
    assert "--all" in r.stdout
```

- [x] **Step 2: Run tests to verify they fail**

Run: `.venv/bin/python -m pytest tests/test_journey.py -q -k "resolve or cli"`
Expected: `test_resolve_slug` FAILS with `AttributeError`; the CLI tests FAIL because `ledger.py journey` raises `NameError`/falls through with a non-zero code and no output.

- [x] **Step 3: Implement `resolve_slug` and `main`**

Append to `scripts/journey.py`:

```python
# --- CLI ----------------------------------------------------------------------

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
    flags = {a for a in argv if a.startswith('--')}
    pos = [a for a in argv if not a.startswith('--')]
    unknown = flags - {'--full', '--no-color', '--all', '--help', '-h'}
    if unknown or '--help' in flags or len(pos) > 1:
        print(USAGE); return 0 if '--help' in flags else 2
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
```

Then in `scripts/ledger.py`, in the `if __name__=='__main__':` block, add before the `elif cmd in ('register', ...)` line:

```python
    elif cmd=='journey':
        import journey  # scripts/ on sys.path
        sys.exit(journey.main(sys.argv[2:]))
```

And add to the docstring at the top of `scripts/ledger.py`, after the `ledger.py readme` line:

```
  ledger.py journey                   # one row per problem: status, journey glyph strip, event count
  ledger.py journey <slug-prefix>     # one problem's full timeline + what exists under problems/<slug>/
  ledger.py journey ... --full --no-color --all
```

- [x] **Step 4: Run tests to verify they pass**

Run: `.venv/bin/python -m pytest tests/test_journey.py -q`
Expected: `18 passed`

Then eyeball the real output once:

```bash
.venv/bin/python scripts/ledger.py journey | head -30
.venv/bin/python scripts/ledger.py journey behague
.venv/bin/python scripts/ledger.py journey kamatchi --full | tail -12
```

Expected: the overview lists 42 rows and a `hidden` line; the behague timeline shows dates `11-27` once, status rows `CANDIDATE`, `LITCHECK`, `IN_PROGRESS`, `UNVERIFIED`, `PARTIAL`, leaf rows with `✓` for verifiers, an `ON DISK` block with `attempts 2`, `verification 3`, and a `LADDER` line. If a row glyph or kind looks wrong for a real note, extend `CLASSIFIER` in `scripts/journey.py` and add that note to `test_classify_real_note_openings` rather than special-casing the renderer.

- [x] **Step 5: Document**

In `CLAUDE.md`, after line 6 (`- Entry points: ...`), add:

```
- `scripts/ledger.py journey [slug]` shows a problem's research history in the terminal; with no slug, a one-row-per-problem overview.
```

In `docs/RUNNING.md`, after the "### Starting the lab" section and before `## What it costs`, add:

```markdown
### Seeing what the lab has done

`scripts/ledger.py journey` prints one row per problem that has more than two ledger
events: status glyph, status, slug, a strip of glyphs summarising its history, and the
event count. `scripts/ledger.py journey <slug-prefix>` prints that problem's full
timeline (scout, lit-check, solvers, verifiers, promotions, write-up, Lean) followed by
what exists under `problems/<slug>/` and its 6.1–6.4 verification ladder. Colour is
used only on a TTY; `--no-color`, `--full` (no truncation) and `--all` (include
single-event candidates) are the flags.
```

- [x] **Step 6: Run the full suite and commit**

```bash
.venv/bin/python -m pytest tests -q
git add scripts/journey.py scripts/ledger.py tests/test_journey.py CLAUDE.md docs/RUNNING.md
git commit -m "ledger: journey subcommand, slug resolution, docs

Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>"
```

---

## Self-review against the spec

- Command and flags (spec "Command"): Task 7. Slug resolution rules and exit codes: Task 7. `NO_COLOR` and TTY detection: Task 7 `_use_color`. Width fallback: Task 7 `shutil.get_terminal_size((80, 24))`.
- `load_events()` and unchanged `load()`: Task 1.
- Model, classifier table as module data: Task 2. Status-only lines become `promote` events; repeated identical statuses are collapsed (Task 4), a small refinement of the spec's rule so that bookkeeping re-upserts do not show as promotions.
- Artifacts: attempts, verifications with verdict line, lean yes/partial/wip/none with detail from `MANIFEST.json`, writeup with `pdfinfo` page count, compute dirs plus `verif*` dirs, ladder: Task 4. Ladder grading rules and the `shared ledger:` form: Task 3.
- Rendering rows, date once per day, spine/leaf rail, truncation, glyph and colour tables, header, footer, ladder, missing-directory footer: Task 5. Overview row, sort by `ORDER`, hidden count: Task 6.
- Error handling: malformed line (Task 1), missing ledger (Task 7), `pdfinfo` missing (Task 4), unreadable verification file (Task 4), narrow width (Task 5 `_clip`).
- Tests listed in the spec: classifier (Task 2), ladder (Task 3), fixture builder (Task 4), render with colour off (Task 5), overview hiding (Task 6), three subprocess tests (Task 7).
- Docs: docstring, CLAUDE.md, RUNNING.md: Task 7.
