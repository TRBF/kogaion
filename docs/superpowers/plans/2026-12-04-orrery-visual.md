# Orrery Visual Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Every problem page on kogaion-lab.com shows a rotating 3D "orrery" of its research history, and every results/ledger row shows a small flat "sigil" badge, both generated from the ledger.

**Architecture:** `scripts/journey.py` (already classifies ledger lines into typed events) gains a site export (`export_journey`) that `scripts/ledger.py export_site` writes into `site/data/ledger.json` as a `journey` field per problem. In the Next.js static site, `site/lib/sigil.ts` holds all pure geometry (bead shapes, core glyphs, status strokes, clock layout, a 3D projector); `Sigil.tsx` (server component) and `Orrery.tsx` (client component) render it.

**Tech Stack:** Python 3 (stdlib, pytest), TypeScript, React 19, Next.js 16 static export, vitest 5, inline SVG. No graphics library.

Spec: `docs/superpowers/specs/2026-12-04-orrery-visual-design.md`. Branch: `orrery-visual` (already created from `origin/main`).

## Global Constraints

- Hue never encodes meaning: all strokes and fills use `currentColor` / the site's `--ink`; only texture, shape, dash and width differ.
- No graphics library, no new runtime dependency in `site/package.json` (vitest is a devDependency only).
- The journey CLI output (`scripts/ledger.py journey ...`) must not change.
- No ledger format change; `journey` is an additional field in `site/data/ledger.json` only.
- Python is `.venv/bin/python`; run Python tests with `.venv/bin/python -m pytest tests -q`.
- Site commands run inside `site/` (`npm test`, `npm run build`). Node 24 is installed.
- Commit messages end with the line `Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>`.
- Never stage `site/out/`, `site/node_modules/`, `.superpowers/` or any `.pem` file.

---

## File structure

| File | Responsibility |
|---|---|
| `scripts/journey.py` (modify) | add `draw_kind`, `LIVE_STATUSES`, `rings`, `export_journey`: ledger lines → the site's `journey` object |
| `scripts/ledger.py` (modify, `export_site`) | write `journey` per problem |
| `tests/test_journey_rings.py` (create) | tests for the export and ring grouping |
| `site/lib/sigil.ts` (create) | pure geometry: types, strokes, core glyphs, bead shapes, clock layout, status arcs, ladder notches, 3D projector, ring frames |
| `site/lib/sigil.test.ts` (create) | vitest for the geometry |
| `site/vitest.config.ts`, `site/package.json` (create/modify) | vitest wiring |
| `site/lib/data.ts` (modify) | `Journey` types on `Problem` |
| `site/components/ShapeEl.tsx` (create) | renders one `Shape` from `sigil.ts` as SVG |
| `site/components/Sigil.tsx` (create) | flat static badge |
| `site/components/Orrery.tsx` (create) | 3D client component |
| `site/app/page.tsx`, `site/app/ledger/page.tsx`, `site/components/Board.tsx`, `site/app/p/[slug]/page.tsx` (modify) | placement |
| `site/app/globals.css` (modify) | `.found__head`, `.sigil`, `.orrery*` styles |

---

### Task 1: Journey export in Python (`rings`, `export_journey`)

**Files:**
- Modify: `scripts/journey.py` (add after `parse_ladder`, before the `# --- problems/<slug>/ on disk` section)
- Test: `tests/test_journey_rings.py`

**Interfaces:**
- Consumes: `journey.classify(note) -> str`, `journey.parse_ladder(vl) -> dict`, `journey.KINDS` (all exist).
- Produces:
  - `journey.LIVE_STATUSES: set[str]`
  - `journey.draw_kind(kind: str) -> str` (one of `lit, compute, solve, verify, writeup, lean, break, other`)
  - `journey.rings(events: list[dict], current_status: str | None) -> list[dict]` with keys `status, from, to, locked`
  - `journey.export_journey(slug: str, lines: list[dict], rec: dict) -> dict` with keys `events, rings, ladder`

- [ ] **Step 1: Write the failing tests**

Create `tests/test_journey_rings.py`:

```python
import pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import journey  # noqa: E402


def L(slug, **kw):
    kw["slug"] = slug
    return kw


MEUNIER = [
    L("m", status="CANDIDATE", note="discovered by scout", t="2026-11-27T14:58:09+00:00", source_short="AIM list"),
    L("m", status="LITCHECK", note="lit-check batch 3 dispatched", t="2026-11-27T18:07:18+00:00"),
    L("m", status="IN_PROGRESS", note="lit-check done. Dispatching computer", t="2026-11-27T18:17:24+00:00"),
    L("m", status="UNVERIFIED", note="Computer round done. Dispatching verifier", t="2026-11-27T20:59:00+00:00"),
    L("m", note="Solver 01 (HM) claims full proof", t="2026-11-27T21:38:00+00:00"),
    L("m", note="Verifier V3: CORRECT", t="2026-11-27T21:41:00+00:00"),
    L("m", note="SESSION SHUTDOWN 2026-11-27", t="2026-11-27T22:46:00+00:00"),
    L("m", status="PARTIAL", note="Verifier V2 CORRECT -> PARTIAL", t="2026-11-30T22:25:00+00:00"),
    L("m", note="write-up written", t="2026-11-30T22:34:00+00:00"),
    L("m", inflight="x"),  # bookkeeping line: no note, no status
]


def test_draw_kind_collapses_lit_and_session():
    assert journey.draw_kind("scout") == "lit"
    assert journey.draw_kind("litcheck") == "lit"
    assert journey.draw_kind("novelty") == "lit"
    assert journey.draw_kind("session") == "break"
    assert journey.draw_kind("verify") == "verify"
    assert journey.draw_kind("nonsense") == "other"


def test_export_events_follow_history_indices_and_carry_status():
    rec = {"slug": "m", "status": "PARTIAL", "verification_level": "6.1 MATCHES; 6.2 NEW; 6.3 3/3 CORRECT; 6.4 none"}
    j = journey.export_journey("m", MEUNIER, rec)
    ev = j["events"]
    assert [e["kind"] for e in ev] == ["lit", "lit", "lit", "compute", "solve", "verify", "break", "verify", "writeup"]
    assert [e["h"] for e in ev] == list(range(9))          # one per note line, in order
    assert [e["status"] for e in ev] == ["CANDIDATE", "LITCHECK", "IN_PROGRESS", "UNVERIFIED", "UNVERIFIED",
                                         "UNVERIFIED", "UNVERIFIED", "PARTIAL", "PARTIAL"]
    assert ev[0]["t"] == "2026-11-27T14:58:09+00:00"
    assert j["ladder"] == {"6.1": "done", "6.2": "done", "6.3": "done", "6.4": "none"}


def test_rings_split_on_status_change_and_lock_finished_problem():
    rec = {"slug": "m", "status": "PARTIAL"}
    r = journey.export_journey("m", MEUNIER, rec)["rings"]
    assert [(x["status"], x["from"], x["to"]) for x in r] == [
        ("CANDIDATE", 0, 1), ("LITCHECK", 1, 2), ("IN_PROGRESS", 2, 3), ("UNVERIFIED", 3, 7), ("PARTIAL", 7, 9)]
    assert all(x["locked"] for x in r)


def test_live_problem_has_exactly_one_unlocked_last_ring():
    lines = MEUNIER[:7]  # ends while UNVERIFIED
    rec = {"slug": "m", "status": "UNVERIFIED"}
    r = journey.export_journey("m", lines, rec)["rings"]
    assert [x["locked"] for x in r] == [True, True, True, False]
    assert r[-1]["status"] == "UNVERIFIED"


def test_status_only_promotion_adds_an_empty_final_ring():
    lines = [L("p", status="OPEN", note="lit-check done", t="2026-12-01T00:00:00+00:00"),
             L("p", status="STALLED", t="2026-12-02T00:00:00+00:00")]
    j = journey.export_journey("p", lines, {"slug": "p", "status": "STALLED"})
    assert len(j["events"]) == 1
    assert j["rings"] == [{"status": "OPEN", "from": 0, "to": 1, "locked": True},
                          {"status": "STALLED", "from": 1, "to": 1, "locked": True}]


def test_single_line_problem():
    lines = [L("c", status="CANDIDATE", note="discovered by scout", t="2026-12-01T00:00:00+00:00")]
    j = journey.export_journey("c", lines, {"slug": "c", "status": "CANDIDATE"})
    assert j["events"] == [{"t": "2026-12-01T00:00:00+00:00", "kind": "lit", "status": "CANDIDATE", "h": 0}]
    assert j["rings"] == [{"status": "CANDIDATE", "from": 0, "to": 1, "locked": False}]
    assert j["ladder"] == {"6.1": "unknown", "6.2": "unknown", "6.3": "unknown", "6.4": "unknown"}


def test_other_slugs_are_ignored_and_whitespace_notes_count_in_history():
    lines = [L("a", status="OPEN", note="   ", t="t1"),   # ledger.load() keeps it in history; it is not an event
             L("b", status="OPEN", note="unrelated", t="t2"),
             L("a", note="Verifier 1: CORRECT", t="t3")]
    j = journey.export_journey("a", lines, {"slug": "a", "status": "OPEN"})
    assert [(e["kind"], e["h"]) for e in j["events"]] == [("verify", 1)]
```

- [ ] **Step 2: Run the tests to verify they fail**

Run: `.venv/bin/python -m pytest tests/test_journey_rings.py -q`
Expected: 7 failures, `AttributeError: module 'journey' has no attribute 'draw_kind'` (and `export_journey`).

- [ ] **Step 3: Implement in `scripts/journey.py`**

Insert after the `parse_ladder` function (before `# --- problems/<slug>/ on disk`):

```python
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

    Events are the note-bearing lines (one bead each, promote lines excluded), with `status` the
    status in force after the line and `h` the index of the note in rec['history'] (ledger.load()
    appends every truthy note there, so h counts truthy notes, including whitespace-only ones).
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
```

- [ ] **Step 4: Run the tests to verify they pass**

Run: `.venv/bin/python -m pytest tests/test_journey_rings.py tests/test_journey.py -q`
Expected: all pass (the existing journey tests confirm the CLI is untouched).

- [ ] **Step 5: Commit**

```bash
git add scripts/journey.py tests/test_journey_rings.py
git commit -m "journey: site export of events, rings and ladder

export_journey(slug, lines, rec) turns a problem's ledger lines into the
website's journey object: one event per note line with the status in force
and its index in history, rings split at every status change (only a live
problem's last ring unlocked), and the parsed 6.1-6.4 ladder.

Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>"
```

---

### Task 2: `export_site` writes `journey`

**Files:**
- Modify: `scripts/ledger.py` (`export_site`, around lines 90-116 on this branch)
- Test: `tests/test_journey_rings.py` (append)

**Interfaces:**
- Consumes: `journey.export_journey(slug, lines, rec)` (Task 1), `ledger.load_events(path=None)`.
- Produces: `ledger.export_site(recs=None, path=None, lines=None)`; each problem object in `site/data/ledger.json` has `journey: {events, rings, ladder}`.

- [ ] **Step 1: Write the failing test**

Append to `tests/test_journey_rings.py`:

```python
import json
import ledger  # noqa: E402


def test_export_site_writes_journey_for_every_problem(tmp_path, monkeypatch):
    led = tmp_path / "ledger.jsonl"
    led.write_text("\n".join(json.dumps(l) for l in MEUNIER + [
        L("c", status="CANDIDATE", note="discovered by scout", t="2026-12-01T00:00:00+00:00")]) + "\n")
    monkeypatch.setattr(ledger, "LEDGER", str(led))
    out = tmp_path / "ledger.json"
    ledger.export_site(path=str(out))
    data = json.loads(out.read_text())
    by = {p["slug"]: p for p in data["problems"]}
    assert set(by) == {"m", "c"}
    jm = by["m"]["journey"]
    assert [e["kind"] for e in jm["events"]][:3] == ["lit", "lit", "lit"]
    assert jm["rings"][-1] == {"status": "PARTIAL", "from": 7, "to": 9, "locked": True}
    assert by["m"]["history"][jm["events"][5]["h"]]["note"] == "Verifier V3: CORRECT"   # h indexes history
    assert by["c"]["journey"]["rings"] == [{"status": "CANDIDATE", "from": 0, "to": 1, "locked": False}]
```

- [ ] **Step 2: Run the test to verify it fails**

Run: `.venv/bin/python -m pytest tests/test_journey_rings.py::test_export_site_writes_journey_for_every_problem -q`
Expected: FAIL with `KeyError: 'journey'`.

- [ ] **Step 3: Implement**

In `scripts/ledger.py`, change the `export_site` signature and body:

```python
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
```

and in the per-record dict, after `'updated': r.get('t'), 'history': r.get('history', []),` add:

```python
            'journey': journey.export_journey(r['slug'], lines, r),
```

- [ ] **Step 4: Run the tests to verify they pass**

Run: `.venv/bin/python -m pytest tests -q`
Expected: all pass (including `tests/test_ledger_scoreboard.py::test_export_site_json`).

- [ ] **Step 5: Regenerate the site JSON and check a real record**

Run: `.venv/bin/python scripts/ledger.py status >/dev/null && python3 -c "import json; d=json.load(open('site/data/ledger.json')); p=[x for x in d['problems'] if x['slug'].startswith('meunier')][0]; print(len(p['journey']['events']), p['journey']['rings'][-1], p['journey']['ladder'])"`
Expected: `15 {'status': 'PARTIAL', 'from': 11, 'to': 15, 'locked': True} {'6.1': 'done', '6.2': 'done', '6.3': 'done', '6.4': 'none'}` (event count may differ by one if the ledger gained lines; the ring must be PARTIAL and locked).

- [ ] **Step 6: Commit**

```bash
git add scripts/ledger.py tests/test_journey_rings.py site/data/ledger.json STATUS.md README.md
git commit -m "ledger: export each problem's journey to the site JSON

Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>"
```

(Only add `STATUS.md`/`README.md`/`RESUME.md` if `git status` shows them changed by the regeneration.)

---

### Task 3: vitest in `site/` and the geometry module `site/lib/sigil.ts`

**Files:**
- Create: `site/vitest.config.ts`, `site/lib/sigil.ts`, `site/lib/sigil.test.ts`
- Modify: `site/package.json` (add `"test": "vitest run"` and devDependency `vitest`)

**Interfaces (produced, used by Tasks 4-6):**

```ts
export type JourneyEvent = { t: string; kind: string; status: string | null; h: number | null };
export type Ring = { status: string | null; from: number; to: number; locked: boolean };
export type Ladder = Record<string, string>;
export type Journey = { events: JourneyEvent[]; rings: Ring[]; ladder: Ladder };
export type Vec3 = [number, number, number];
export type Shape =
  | { k: "circle"; cx: number; cy: number; r: number; fill: boolean; w?: number }
  | { k: "poly"; pts: [number, number][]; fill: boolean; w?: number }
  | { k: "line"; x1: number; y1: number; x2: number; y2: number; w: number; dash?: string }
  | { k: "path"; d: string; fill: boolean; w: number; dash?: string };
export type Stroke = { width: number; dash: string };
export function strokeFor(status: string | null | undefined): Stroke;
export function coreShapes(status: string | null | undefined, r: number): Shape[];
export function beadShapes(kind: string, x: number, y: number, s: number): Shape[];
export function clockLayout(events: JourneyEvent[], R: number): { x: number; y: number; kind: string; i: number }[];
export function statusArcs(events: JourneyEvent[]): { a0: number; a1: number; status: string | null }[];
export function arcPath(a0: number, a1: number, r: number): string;
export function ladderNotches(ladder: Ladder | undefined, R: number): Shape[];
export function project(p: Vec3, yaw: number, tilt: number): Vec3;   // [x, y, depth]
export function ring3(r: number, axisTilt: number, spin: number, steps: number): Vec3[];
export function ringFrame(i: number): number;                         // axis tilt per ring index
export function ringRadius(i: number, count: number): number;
export function beadPoint3(r: number, axisTilt: number, spin: number, j: number, count: number): Vec3;
export function depthOpacity(depth: number): number;
```

- [ ] **Step 1: Wire vitest**

Run inside `site/`: `npm install --save-dev vitest@^5`
Add to `site/package.json` scripts: `"test": "vitest run"`.

Create `site/vitest.config.ts`:

```ts
import { defineConfig } from "vitest/config";

export default defineConfig({
  test: { include: ["lib/**/*.test.ts"], environment: "node" },
});
```

- [ ] **Step 2: Write the failing tests**

Create `site/lib/sigil.test.ts`:

```ts
import { describe, expect, it } from "vitest";
import {
  arcPath, beadPoint3, beadShapes, clockLayout, coreShapes, depthOpacity, ladderNotches, project, ring3,
  ringFrame, ringRadius, statusArcs, strokeFor, type JourneyEvent,
} from "./sigil";

const ev = (kind: string, status: string): JourneyEvent => ({ t: "2026-11-27T00:00:00+00:00", kind, status, h: 0 });
const EVENTS = [ev("lit", "CANDIDATE"), ev("lit", "OPEN"), ev("compute", "OPEN"), ev("solve", "UNVERIFIED"),
  ev("verify", "UNVERIFIED"), ev("verify", "PARTIAL"), ev("writeup", "PARTIAL"), ev("mystery", "PARTIAL")];

describe("strokeFor", () => {
  it("styles known statuses and falls back to a hairline", () => {
    expect(strokeFor("PARTIAL")).toEqual({ width: 5, dash: "none" });
    expect(strokeFor("OPEN")).toEqual({ width: 2, dash: "4 2" });
    expect(strokeFor("UNVERIFIED")).toEqual({ width: 2, dash: "1 3" });
    expect(strokeFor("SOLVED_FORMAL").width).toBe(8);
    expect(strokeFor("WHATEVER")).toEqual({ width: 1, dash: "none" });
    expect(strokeFor(null)).toEqual({ width: 1, dash: "none" });
  });
});

describe("coreShapes", () => {
  it("always starts with the outline circle and never throws on unknown status", () => {
    for (const s of ["CANDIDATE", "OPEN", "UNVERIFIED", "PARTIAL", "SOLVED_INFORMAL", "SOLVED_FORMAL", "STALLED",
      "ALREADY_SOLVED", "AMBIGUOUS", "PARKED", "NOPE", null]) {
      const shapes = coreShapes(s, 10);
      expect(shapes.length).toBeGreaterThan(0);
      expect(shapes[0].k).toBe("circle");
    }
    expect(coreShapes("SOLVED_FORMAL", 10).filter((s) => s.k === "circle").length).toBe(2);
    expect(coreShapes("STALLED", 10).some((s) => s.k === "line")).toBe(true);
  });
});

describe("beadShapes", () => {
  it("maps each kind to a distinct shape and unknown kinds to a dot", () => {
    expect(beadShapes("verify", 0, 0, 1)[0]).toMatchObject({ k: "circle", fill: true });
    expect(beadShapes("lit", 0, 0, 1)[0]).toMatchObject({ k: "circle", fill: false });
    expect(beadShapes("solve", 0, 0, 1)[0].k).toBe("poly");
    expect(beadShapes("compute", 0, 0, 1)[0].k).toBe("poly");
    expect(beadShapes("break", 0, 0, 1)[0].k).toBe("line");
    expect(beadShapes("mystery", 5, 6, 1)[0]).toMatchObject({ k: "circle", cx: 5, cy: 6, fill: true });
  });
});

describe("clockLayout", () => {
  it("starts at the top, goes clockwise, and puts lit outside verify", () => {
    const pts = clockLayout(EVENTS, 100);
    expect(pts).toHaveLength(EVENTS.length);
    expect(pts[0].x).toBeCloseTo(0, 5);
    expect(pts[0].y).toBeLessThan(0);                       // first event straight up
    expect(pts[2].x).toBeGreaterThan(0);                    // a quarter lap later: to the right
    const r = (p: { x: number; y: number }) => Math.hypot(p.x, p.y);
    expect(r(pts[0])).toBeGreaterThan(r(pts[4]));           // lit outside verify
    expect(r(pts[4])).toBeGreaterThan(r(pts[6]));           // verify outside writeup
    expect(clockLayout([], 100)).toEqual([]);
  });
});

describe("statusArcs", () => {
  it("merges runs of equal status and spans the full circle", () => {
    const arcs = statusArcs(EVENTS);
    expect(arcs.map((a) => a.status)).toEqual(["CANDIDATE", "OPEN", "UNVERIFIED", "PARTIAL"]);
    expect(arcs[0].a0).toBeCloseTo(-Math.PI / 2);
    expect(arcs[arcs.length - 1].a1).toBeCloseTo(1.5 * Math.PI);
    expect(statusArcs([])).toEqual([]);
  });
  it("arcPath draws a large arc flag for spans over half a turn", () => {
    expect(arcPath(0, Math.PI / 2, 10)).toMatch(/A10,10 0 0,1/);
    expect(arcPath(0, 1.5 * Math.PI, 10)).toMatch(/A10,10 0 1,1/);
  });
});

describe("ladderNotches", () => {
  it("draws thick notches for done, thin for partial, none otherwise", () => {
    const n = ladderNotches({ "6.1": "done", "6.2": "partial", "6.3": "none", "6.4": "unknown" }, 100);
    expect(n).toHaveLength(2);
    expect(n[0]).toMatchObject({ k: "line", w: 3 });
    expect(n[1]).toMatchObject({ k: "line", w: 1.2 });
    expect(n[0].k === "line" && n[0].y1 < 0 && Math.abs(n[0].x1) < 1e-6).toBe(true);   // 6.1 at the top
    expect(ladderNotches(undefined, 100)).toEqual([]);
  });
});

describe("3d", () => {
  it("project leaves the origin alone and rotates a point on the x axis around y", () => {
    expect(project([0, 0, 0], 1.2, 0.3)).toEqual([0, 0, 0]);
    const [x, , depth] = project([10, 0, 0], Math.PI / 2, 0);
    expect(x).toBeCloseTo(0, 5);
    expect(Math.abs(depth)).toBeCloseTo(10, 5);
  });
  it("ring3 closes on itself and beadPoint3 lies on the ring", () => {
    const pts = ring3(50, 0.4, 0.7, 36);
    expect(pts).toHaveLength(37);
    expect(pts[0][0]).toBeCloseTo(pts[36][0], 6);
    expect(pts[0][2]).toBeCloseTo(pts[36][2], 6);
    const b = beadPoint3(50, 0.4, 0.7, 0, 4);
    expect(Math.hypot(b[0], b[1], b[2])).toBeCloseTo(50, 6);
  });
  it("ring frames and radii are deterministic and spread", () => {
    expect(ringFrame(2)).toBe(ringFrame(2));
    expect(ringFrame(0)).not.toBe(ringFrame(1));
    expect(ringRadius(0, 1)).toBe(70);
    expect(ringRadius(0, 3)).toBe(30);
    expect(ringRadius(2, 3)).toBe(100);
    expect(depthOpacity(-100)).toBeGreaterThan(depthOpacity(100));
    expect(depthOpacity(1e9)).toBeGreaterThanOrEqual(0.25);
  });
});
```

- [ ] **Step 3: Run the tests to verify they fail**

Run inside `site/`: `npm test`
Expected: FAIL, `Cannot find module './sigil'`.

- [ ] **Step 4: Implement `site/lib/sigil.ts`**

```ts
// Pure geometry for the sigil (flat badge) and the orrery (3D figure). No React, no DOM.
// Spec: docs/superpowers/specs/2026-12-04-orrery-visual-design.md. Hue never carries meaning here.

export type JourneyEvent = { t: string; kind: string; status: string | null; h: number | null };
export type Ring = { status: string | null; from: number; to: number; locked: boolean };
export type Ladder = Record<string, string>;
export type Journey = { events: JourneyEvent[]; rings: Ring[]; ladder: Ladder };
export type Vec3 = [number, number, number];
export type Shape =
  | { k: "circle"; cx: number; cy: number; r: number; fill: boolean; w?: number }
  | { k: "poly"; pts: [number, number][]; fill: boolean; w?: number }
  | { k: "line"; x1: number; y1: number; x2: number; y2: number; w: number; dash?: string }
  | { k: "path"; d: string; fill: boolean; w: number; dash?: string };
export type Stroke = { width: number; dash: string };

const STROKE: Record<string, Stroke> = {
  CANDIDATE: { width: 1, dash: "none" }, LITCHECK: { width: 1, dash: "none" },
  OPEN: { width: 2, dash: "4 2" }, IN_PROGRESS: { width: 2, dash: "4 2" },
  UNVERIFIED: { width: 2, dash: "1 3" },
  PARTIAL: { width: 5, dash: "none" }, SOLVED_INFORMAL: { width: 5, dash: "none" },
  SOLVED_FORMAL: { width: 8, dash: "none" },
  STALLED: { width: 1.5, dash: "6 6" }, SKIPPED: { width: 1, dash: "6 6" }, REJECTED: { width: 1, dash: "6 6" }, POLICY: { width: 1, dash: "6 6" },
  ALREADY_SOLVED: { width: 1, dash: "none" }, KNOWN_RESULT: { width: 1, dash: "none" },
  AMBIGUOUS: { width: 1, dash: "2 2" }, PARKED: { width: 1, dash: "2 6" },
};
export function strokeFor(status: string | null | undefined): Stroke {
  return (status && STROKE[status]) || { width: 1, dash: "none" };
}

export function coreShapes(status: string | null | undefined, r: number): Shape[] {
  const s = status ?? "";
  if (s === "SOLVED_FORMAL") return [{ k: "circle", cx: 0, cy: 0, r, fill: true }, { k: "circle", cx: 0, cy: 0, r: r * 1.6, fill: false, w: 1.2 }];
  if (s === "SOLVED_INFORMAL") return [{ k: "circle", cx: 0, cy: 0, r, fill: true }];
  const outline: Shape = { k: "circle", cx: 0, cy: 0, r: s === "CANDIDATE" || s === "LITCHECK" ? r * 0.55 : r, fill: false, w: 1.5 };
  const half = (sweep: 0 | 1): Shape => ({ k: "path", d: `M0,${-r} A${r},${r} 0 0,${sweep} 0,${r} Z`, fill: true, w: 0 });
  switch (s) {
    case "PARTIAL": return [outline, half(1)];
    case "OPEN": case "IN_PROGRESS": return [outline, { k: "path", d: `M0,${-r} A${r},${r} 0 0,0 0,${r} Z`, fill: true, w: 0, dash: "faint" }];  // faint left half (ShapeEl renders dash "faint" at 35% opacity)
    case "UNVERIFIED": case "AMBIGUOUS": return [outline, { k: "circle", cx: 0, cy: 0, r: r * 0.35, fill: true }];
    case "STALLED": case "SKIPPED": case "REJECTED": case "POLICY":
      return [outline, { k: "line", x1: -r * 0.8, y1: r * 0.8, x2: r * 0.8, y2: -r * 0.8, w: 1.5 }];
    case "ALREADY_SOLVED": case "KNOWN_RESULT": return [outline, { k: "circle", cx: 0, cy: 0, r: r * 0.5, fill: false, w: 1.2 }];
    default: return [outline];
  }
}

export function beadShapes(kind: string, x: number, y: number, s: number): Shape[] {
  switch (kind) {
    case "verify": return [{ k: "circle", cx: x, cy: y, r: 4.5 * s, fill: true }];
    case "lit": return [{ k: "circle", cx: x, cy: y, r: 3 * s, fill: false, w: 1.2 }];
    case "compute": return [{ k: "poly", pts: [[x - 4 * s, y - 4 * s], [x + 4 * s, y - 4 * s], [x + 4 * s, y + 4 * s], [x - 4 * s, y + 4 * s]], fill: false, w: 1.5 }];
    case "solve": return [{ k: "poly", pts: [[x, y - 6 * s], [x + 5.5 * s, y + 4 * s], [x - 5.5 * s, y + 4 * s]], fill: false, w: 1.5 }];
    case "writeup": return [{ k: "poly", pts: [[x, y - 5 * s], [x + 5 * s, y], [x, y + 5 * s], [x - 5 * s, y]], fill: true }];
    case "lean": return [{ k: "poly", pts: [[x, y - 7 * s], [x + 4 * s, y], [x, y + 7 * s], [x - 4 * s, y]], fill: true }];
    case "break": return [{ k: "line", x1: x - 4 * s, y1: y - 4 * s, x2: x + 4 * s, y2: y + 4 * s, w: 1.5 }];
    default: return [{ k: "circle", cx: x, cy: y, r: 1.5 * s, fill: true }];
  }
}

// Clock layout: angle = time (index), radius = kind (lit outermost, lean innermost). Fractions of R.
const CLOCK_RADIUS: Record<string, number> = { lit: 0.88, other: 0.8, compute: 0.7, break: 0.62, solve: 0.53, verify: 0.38, writeup: 0.25, lean: 0.17 };
export function angleAt(i: number, n: number): number { return -Math.PI / 2 + (i / Math.max(n, 1)) * 2 * Math.PI; }

export function clockLayout(events: JourneyEvent[], R: number): { x: number; y: number; kind: string; i: number }[] {
  const n = events.length;
  return events.map((e, i) => {
    const a = angleAt(i, n), r = R * (CLOCK_RADIUS[e.kind] ?? CLOCK_RADIUS.other);
    return { x: r * Math.cos(a), y: r * Math.sin(a), kind: e.kind, i };
  });
}

export function statusArcs(events: JourneyEvent[]): { a0: number; a1: number; status: string | null }[] {
  const n = events.length, out: { a0: number; a1: number; status: string | null }[] = [];
  events.forEach((e, i) => {
    const last = out[out.length - 1];
    if (last && last.status === e.status) last.a1 = angleAt(i + 1, n);
    else out.push({ a0: angleAt(i, n), a1: angleAt(i + 1, n), status: e.status });
  });
  return out;
}

export function arcPath(a0: number, a1: number, r: number): string {
  const f = (v: number) => Number(v.toFixed(3));
  const x0 = f(r * Math.cos(a0)), y0 = f(r * Math.sin(a0)), x1 = f(r * Math.cos(a1)), y1 = f(r * Math.sin(a1));
  const large = a1 - a0 > Math.PI ? 1 : 0;
  return `M${x0},${y0} A${r},${r} 0 ${large},1 ${x1},${y1}`;
}

const RUNGS = ["6.1", "6.2", "6.3", "6.4"];
export function ladderNotches(ladder: Ladder | undefined, R: number): Shape[] {
  if (!ladder) return [];
  const out: Shape[] = [];
  RUNGS.forEach((rung, i) => {
    const g = ladder[rung];
    if (g !== "done" && g !== "partial") return;
    const a = -Math.PI / 2 + (i * Math.PI) / 2, x = R * Math.cos(a), y = R * Math.sin(a);
    out.push({ k: "line", x1: x * 0.93, y1: y * 0.93, x2: x * 1.1, y2: y * 1.1, w: g === "done" ? 3 : 1.2 });
  });
  return out;
}

// --- 3D ----------------------------------------------------------------------------------------
// Right-handed, y down (SVG), camera looking along +z. yaw rotates about y, tilt about x, then weak perspective.
export function project(p: Vec3, yaw: number, tilt: number): Vec3 {
  const [x, y, z] = p;
  const c = Math.cos(yaw), s = Math.sin(yaw);
  const x1 = x * c + z * s, z1 = -x * s + z * c;
  const ct = Math.cos(tilt), st = Math.sin(tilt);
  const y2 = y * ct - z1 * st, z2 = y * st + z1 * ct;
  const f = 1 / (1 + z2 / 500);
  return [x1 * f, y2 * f, z2];
}

function orient(p: Vec3, axisTilt: number, spin: number): Vec3 {
  const y = p[1] * Math.cos(axisTilt) - p[2] * Math.sin(axisTilt), z = p[1] * Math.sin(axisTilt) + p[2] * Math.cos(axisTilt);
  const x2 = p[0] * Math.cos(spin) + z * Math.sin(spin), z2 = -p[0] * Math.sin(spin) + z * Math.cos(spin);
  return [x2, y, z2];
}

export function ring3(r: number, axisTilt: number, spin: number, steps: number): Vec3[] {
  const out: Vec3[] = [];
  for (let i = 0; i <= steps; i++) {
    const a = (i / steps) * 2 * Math.PI;
    out.push(orient([r * Math.cos(a), 0, r * Math.sin(a)], axisTilt, spin));
  }
  return out;
}

export function beadPoint3(r: number, axisTilt: number, spin: number, j: number, count: number): Vec3 {
  const a = ((j + 0.5) / Math.max(count, 1)) * 2 * Math.PI;
  return orient([r * Math.cos(a), 0, r * Math.sin(a)], axisTilt, spin);
}

const FRAMES = [0.3, 1.1, 0.6, 1.4, 0.9, 0.2, 1.25, 0.45];
export function ringFrame(i: number): number { return FRAMES[i % FRAMES.length]; }
export function ringRadius(i: number, count: number): number { return count <= 1 ? 70 : 30 + (70 * i) / (count - 1); }
export function depthOpacity(depth: number): number { return Math.max(0.25, Math.min(1, 0.65 - depth / 300)); }
```

- [ ] **Step 5: Run the tests to verify they pass**

Run inside `site/`: `npm test`
Expected: all green (6 describe blocks).

- [ ] **Step 6: Commit**

```bash
git add site/package.json site/package-lock.json site/vitest.config.ts site/lib/sigil.ts site/lib/sigil.test.ts
git commit -m "site: sigil geometry module with vitest

Pure functions for the research-history figures: status strokes, core
glyphs, bead shapes, clock layout, status arcs, ladder notches and a small
3D projector with tilted rings.

Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>"
```

---

### Task 4: `ShapeEl`, `Sigil` badge, and its placement in the results list and the ledger board

**Files:**
- Create: `site/components/ShapeEl.tsx`, `site/components/Sigil.tsx`
- Modify: `site/lib/data.ts` (types), `site/app/page.tsx` (results rows), `site/app/ledger/page.tsx` + `site/components/Board.tsx` (board rows), `site/app/globals.css`

**Interfaces:**
- Consumes: everything exported by `site/lib/sigil.ts` (Task 3); `Problem.journey?: Journey` (added here).
- Produces: `ShapeEl({ s: Shape; opacity?: number })`, `Sigil({ journey?: Journey; status: string; size?: number })`, Board prop `localJourneys: Record<string, { journey: Journey; status: string }>`.

- [ ] **Step 1: Types in `site/lib/data.ts`**

Add after the `HistoryEntry` type:

```ts
import type { Journey } from "@/lib/sigil";
```
(put the import at the top with the others) and in `Problem` add the field:

```ts
  journey?: Journey;
```

- [ ] **Step 2: Create `site/components/ShapeEl.tsx`**

```tsx
import type { Shape } from "@/lib/sigil";

/** One geometry primitive from lib/sigil as SVG, in currentColor. */
export default function ShapeEl({ s, opacity = 1 }: { s: Shape; opacity?: number }) {
  const faint = "dash" in s && s.dash === "faint";
  const o = faint ? opacity * 0.35 : opacity;
  switch (s.k) {
    case "circle":
      return s.fill
        ? <circle cx={s.cx} cy={s.cy} r={s.r} fill="currentColor" opacity={o} />
        : <circle cx={s.cx} cy={s.cy} r={s.r} fill="none" stroke="currentColor" strokeWidth={s.w ?? 1.2} opacity={o} />;
    case "poly":
      return <polygon points={s.pts.map((p) => `${p[0]},${p[1]}`).join(" ")} fill={s.fill ? "currentColor" : "var(--paper)"} stroke="currentColor" strokeWidth={s.fill ? 0 : (s.w ?? 1.5)} opacity={o} />;
    case "line":
      return <line x1={s.x1} y1={s.y1} x2={s.x2} y2={s.y2} stroke="currentColor" strokeWidth={s.w} strokeDasharray={s.dash && s.dash !== "faint" ? s.dash : undefined} opacity={o} />;
    case "path":
      return <path d={s.d} fill={s.fill ? "currentColor" : "none"} stroke={s.fill ? "none" : "currentColor"} strokeWidth={s.w} strokeDasharray={s.dash && s.dash !== "faint" && s.dash !== "none" ? s.dash : undefined} opacity={o} />;
  }
}
```

- [ ] **Step 3: Create `site/components/Sigil.tsx`**

```tsx
import ShapeEl from "@/components/ShapeEl";
import { STATUS_LABEL } from "@/lib/data";
import { arcPath, beadShapes, clockLayout, coreShapes, ladderNotches, statusArcs, strokeFor, type Journey } from "@/lib/sigil";

const R = 100;

/** The flat research-history badge: events on a clock, verifier spokes, status ring, ladder notches, status core. */
export default function Sigil({ journey, status, size = 28 }: { journey?: Journey; status: string; size?: number }) {
  if (!journey) return null;
  const pts = clockLayout(journey.events, R);
  const line = pts.map((p, i) => `${i ? "L" : "M"}${p.x.toFixed(1)},${p.y.toFixed(1)}`).join(" ");
  return (
    <svg className="sigil" width={size} height={size} viewBox="-112 -112 224 224" role="img" aria-label={`research history, ${STATUS_LABEL[status] ?? status}`}>
      {statusArcs(journey.events).map((a, i) => {
        const st = strokeFor(a.status);
        return <path key={`a${i}`} d={arcPath(a.a0, a.a1, 104)} fill="none" stroke="currentColor" strokeWidth={st.width} strokeDasharray={st.dash === "none" ? undefined : st.dash} />;
      })}
      {journey.events.length === 0 && <circle r={104} fill="none" stroke="currentColor" strokeWidth={1} />}
      {ladderNotches(journey.ladder, 104).map((s, i) => <ShapeEl key={`l${i}`} s={s} />)}
      {pts.length > 1 && <path d={line} fill="none" stroke="currentColor" strokeWidth={1.2} strokeLinejoin="round" />}
      {pts.filter((p) => p.kind === "verify").map((p) => <line key={`s${p.i}`} x1={p.x} y1={p.y} x2={0} y2={0} stroke="currentColor" strokeWidth={0.8} />)}
      {pts.flatMap((p) => beadShapes(p.kind, p.x, p.y, 1.3).map((s, j) => <ShapeEl key={`b${p.i}-${j}`} s={s} />))}
      {coreShapes(status, 11).map((s, i) => <ShapeEl key={`c${i}`} s={s} />)}
    </svg>
  );
}
```

- [ ] **Step 4: Place it in the results list (`site/app/page.tsx`)**

Add `import Sigil from "@/components/Sigil";` next to the `Glyph` import. In the `res.map` block replace

```tsx
                <Link className="found__title" href={`/p/${p.slug}/`}>{humanTitle(p)}</Link>
```
with
```tsx
                <div className="found__head">
                  <Sigil journey={p.journey} status={p.status} size={28} />
                  <Link className="found__title" href={`/p/${p.slug}/`}>{humanTitle(p)}</Link>
                </div>
```

- [ ] **Step 5: Place it in the board rows**

In `site/app/ledger/page.tsx`, where `localSlugs`/`localTitles` are built, add:

```tsx
  const localJourneys: Record<string, { journey: Journey; status: string }> = {};
  for (const p of ledger.problems) if (p.journey) localJourneys[p.slug] = { journey: p.journey, status: p.status };
```
with `import type { Journey } from "@/lib/sigil";` at the top, and pass `localJourneys={localJourneys}` to `<Board ... />`.

In `site/components/Board.tsx`: add `import Sigil from "@/components/Sigil";` and `import type { Journey } from "@/lib/sigil";`; extend `Props`:

```ts
type Props = { initial: Shared; boardUrl: string; localSlugs: string[]; localTitles: Record<string, string>; localJourneys: Record<string, { journey: Journey; status: string }> };
```
destructure `localJourneys` in the component signature, and in the problems table change the `board__prob` cell to:

```tsx
                  <td className="board__prob">
                    {here && p.slug && localJourneys[p.slug] && <Sigil journey={localJourneys[p.slug].journey} status={localJourneys[p.slug].status} size={22} />}
                    {here ? <Link href={`/p/${p.slug}/`}>{title(p)}</Link> : <span>{title(p)}</span>}
                    {p.slug && title(p) !== p.slug && <span className="mono muted">{p.slug}</span>}
                  </td>
```

- [ ] **Step 6: CSS in `site/app/globals.css`** (append)

```css
/* research-history figures */
.sigil { display: inline-block; vertical-align: middle; flex: none; color: var(--ink); }
.found__head { display: flex; align-items: center; gap: 10px; }
.board__prob .sigil { margin-right: 8px; }
```

- [ ] **Step 7: Build**

Run inside `site/`: `npm run build`
Expected: build succeeds; `grep -c '<svg class="sigil"' out/index.html` prints the number of results (currently 13 or more).

- [ ] **Step 8: Commit**

```bash
git add site/lib/data.ts site/components/ShapeEl.tsx site/components/Sigil.tsx site/app/page.tsx site/app/ledger/page.tsx site/components/Board.tsx site/app/globals.css
git commit -m "site: sigil badge on results and board rows

Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>"
```

---

### Task 5: `Orrery` static figure on the problem page

**Files:**
- Create: `site/components/Orrery.tsx`
- Modify: `site/app/p/[slug]/page.tsx`, `site/app/globals.css`

**Interfaces:**
- Consumes: `site/lib/sigil.ts` (Task 3), `ShapeEl` (Task 4), `HistoryEntry` from `@/lib/data`.
- Produces: `Orrery({ journey?: Journey; status: string; history: HistoryEntry[]; size?: number })`. Internal pure helper `frame(journey, status, yaw, now)` returns the drawable primitives; Task 6 adds interaction on top of this file.

- [ ] **Step 1: Create `site/components/Orrery.tsx`** (static: one frame at yaw 0, no effects yet)

```tsx
"use client";
import ShapeEl from "@/components/ShapeEl";
import { STATUS_LABEL, fmtDate, type HistoryEntry } from "@/lib/data";
import { beadPoint3, beadShapes, coreShapes, depthOpacity, project, ring3, ringFrame, ringRadius, strokeFor, type Journey, type Ring, type Vec3 } from "@/lib/sigil";

const TILT = 0.25;
const STEPS = 72;
const IDLE_SPIN = 0.35;      // rad/s, unlocked rings and idle yaw

type Bead = { ring: number; event: number; p: Vec3; kind: string };
type Drawn = { rings: { ring: number; pts: Vec3[]; status: string | null; locked: boolean }[]; beads: Bead[]; core: Vec3 };

/** Everything to draw for one frame. Pure. `t` is seconds; unlocked rings spin with it. */
export function frame(journey: Journey, yaw: number, t: number): Drawn {
  const n = journey.rings.length;
  const rings = journey.rings.map((r: Ring, i: number) => {
    const spin = r.locked ? i : i + t * IDLE_SPIN * 2;
    return { ring: i, status: r.status, locked: r.locked, pts: ring3(ringRadius(i, n), ringFrame(i), spin, STEPS).map((p) => project(p, yaw, TILT)) };
  });
  const beads: Bead[] = [];
  journey.rings.forEach((r, i) => {
    const count = r.to - r.from, spin = r.locked ? i : i + t * IDLE_SPIN * 2;
    for (let j = 0; j < count; j++) {
      const e = journey.events[r.from + j];
      if (!e) continue;
      beads.push({ ring: i, event: r.from + j, kind: e.kind, p: project(beadPoint3(ringRadius(i, n), ringFrame(i), spin, j, count), yaw, TILT) });
    }
  });
  return { rings, beads, core: project([0, 0, 0], yaw, TILT) };
}

function polyline(pts: Vec3[]): string { return pts.map((p, i) => `${i ? "L" : "M"}${p[0].toFixed(1)},${p[1].toFixed(1)}`).join(" "); }

export function noteFor(history: HistoryEntry[], h: number | null): string { return h == null ? "" : history[h]?.note ?? ""; }

export default function Orrery({ journey, status, history, size = 280 }: { journey?: Journey; status: string; history: HistoryEntry[]; size?: number }) {
  if (!journey) return null;
  const d = frame(journey, 0, 0);
  const beadScale = (ring: number) => (journey.rings[ring].to - journey.rings[ring].from > 12 ? 0.7 : 1);
  return (
    <div className="orrery" style={{ width: size }}>
      <svg width={size} height={size} viewBox="-120 -120 240 240" role="img" aria-label={`research history as an orrery, ${STATUS_LABEL[status] ?? status}`}>
        {d.rings.map((r) => {
          const st = strokeFor(r.status);
          const depth = r.pts.reduce((a, p) => a + p[2], 0) / r.pts.length;
          return <path key={`r${r.ring}`} d={polyline(r.pts)} fill="none" stroke="currentColor"
            strokeWidth={r.locked ? st.width * 0.6 + 0.6 : 1} strokeDasharray={r.locked ? (st.dash === "none" ? undefined : st.dash) : "3 3"} opacity={depthOpacity(depth)} />;
        })}
        {d.beads.filter((b) => b.kind === "verify").map((b) => <line key={`s${b.event}`} x1={b.p[0]} y1={b.p[1]} x2={d.core[0]} y2={d.core[1]} stroke="currentColor" strokeWidth={0.8} opacity={depthOpacity(b.p[2])} />)}
        {d.beads.flatMap((b) => beadShapes(b.kind, b.p[0], b.p[1], (1 - b.p[2] / 700) * beadScale(b.ring)).map((s, j) =>
          <ShapeEl key={`b${b.event}-${j}`} s={s} opacity={depthOpacity(b.p[2])} />))}
        {coreShapes(status, 9).map((s, i) => <ShapeEl key={`c${i}`} s={s} />)}
      </svg>
      <p className="orrery__hint mono muted">{journey.events.length} events · {fmtDate(journey.events[0]?.t)}{journey.events.length > 1 ? ` → ${fmtDate(journey.events[journey.events.length - 1].t)}` : ""}</p>
    </div>
  );
}
```

- [ ] **Step 2: Place it on the problem page**

In `site/app/p/[slug]/page.tsx` add `import Orrery from "@/components/Orrery";` and, as the first child of `<aside>` (before the Scores block):

```tsx
          <div className="block block--figure">
            <Orrery journey={p.journey} status={p.status} history={p.history} />
          </div>
```

- [ ] **Step 3: CSS** (append to `site/app/globals.css`)

```css
.orrery { position: relative; max-width: 100%; color: var(--ink); }
.orrery svg { display: block; width: 100%; height: auto; touch-action: none; }
.orrery__hint { font-size: 11px; margin: 6px 0 0; }
.block--figure { padding-top: 0; }
```

- [ ] **Step 4: Build and inspect one page**

Run inside `site/`: `npm run build && grep -c '<path' out/p/meunier-stable-kneser-chromatic-number/index.html`
Expected: build succeeds; the count is at least 5 (the rings) — the figure is server-rendered.

- [ ] **Step 5: Commit**

```bash
git add site/components/Orrery.tsx 'site/app/p/[slug]/page.tsx' site/app/globals.css
git commit -m "site: static orrery on the problem page

Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>"
```

---

### Task 6: Orrery interaction: rotation, drag, reduced motion, visibility, hover, ring isolate

**Files:**
- Modify: `site/components/Orrery.tsx` (replace the default export; keep `frame`, `noteFor`, `polyline`), `site/app/globals.css`

**Interfaces:**
- Consumes: `frame`, `noteFor` from Task 5.
- Produces: the finished component; same props.

- [ ] **Step 1: Replace the default export in `site/components/Orrery.tsx`**

Add to the imports at the top: `import { useEffect, useRef, useState, type PointerEvent as RPointerEvent } from "react";`

Replace the `export default function Orrery(...) {...}` with:

```tsx
export default function Orrery({ journey, status, history, size = 280 }: { journey?: Journey; status: string; history: HistoryEntry[]; size?: number }) {
  const [yaw, setYaw] = useState(0);
  const [t, setT] = useState(0);
  const [hover, setHover] = useState<number | null>(null);
  const [picked, setPicked] = useState<number | null>(null);
  const host = useRef<HTMLDivElement>(null);
  const drag = useRef<{ x: number; yaw: number } | null>(null);
  const live = useRef(true);        // on screen and tab visible
  const animate = useRef(true);     // false under prefers-reduced-motion

  // Animation loop: idle yaw and spinning unlocked rings, only while visible and not dragging.
  useEffect(() => {
    if (typeof window === "undefined") return;
    animate.current = !window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    if (!animate.current) return;
    let raf = 0, last = performance.now();
    const tick = (now: number) => {
      const dt = Math.min(0.1, (now - last) / 1000); last = now;
      if (live.current && !drag.current) { setYaw((y) => y + dt * IDLE_SPIN); setT((v) => v + dt); }
      raf = requestAnimationFrame(tick);
    };
    raf = requestAnimationFrame(tick);
    const io = host.current ? new IntersectionObserver((es) => { live.current = es.some((e) => e.isIntersecting) && !document.hidden; }) : null;
    if (host.current && io) io.observe(host.current);
    const vis = () => { live.current = !document.hidden; };
    document.addEventListener("visibilitychange", vis);
    return () => { cancelAnimationFrame(raf); io?.disconnect(); document.removeEventListener("visibilitychange", vis); };
  }, []);

  useEffect(() => {
    const esc = (e: KeyboardEvent) => { if (e.key === "Escape") setPicked(null); };
    document.addEventListener("keydown", esc);
    return () => document.removeEventListener("keydown", esc);
  }, []);

  if (!journey) return null;
  const d = frame(journey, yaw, t);
  const beadScale = (ring: number) => (journey.rings[ring].to - journey.rings[ring].from > 12 ? 0.7 : 1);
  const dim = (ring: number) => (picked == null || picked === ring ? 1 : 0.15);
  const hovered = hover == null ? null : journey.events[hover];
  const hoverBead = hover == null ? null : d.beads.find((b) => b.event === hover) ?? null;

  const onDown = (e: RPointerEvent<SVGSVGElement>) => { drag.current = { x: e.clientX, yaw }; e.currentTarget.setPointerCapture(e.pointerId); };
  const onMove = (e: RPointerEvent<SVGSVGElement>) => { if (drag.current) setYaw(drag.current.yaw + (e.clientX - drag.current.x) * 0.01); };
  const onUp = () => { drag.current = null; };

  return (
    <div className="orrery" style={{ width: size }} ref={host}>
      <svg width={size} height={size} viewBox="-120 -120 240 240" role="img" aria-label={`research history as an orrery, ${STATUS_LABEL[status] ?? status}`}
        onPointerDown={onDown} onPointerMove={onMove} onPointerUp={onUp} onPointerCancel={onUp}>
        {d.rings.map((r) => {
          const st = strokeFor(r.status);
          const depth = r.pts.reduce((a, p) => a + p[2], 0) / r.pts.length;
          return <path key={`r${r.ring}`} d={polyline(r.pts)} fill="none" stroke="currentColor" className="orrery__ring"
            strokeWidth={r.locked ? st.width * 0.6 + 0.6 : 1} strokeDasharray={r.locked ? (st.dash === "none" ? undefined : st.dash) : "3 3"}
            opacity={depthOpacity(depth) * dim(r.ring)} onClick={() => setPicked(picked === r.ring ? null : r.ring)} />;
        })}
        {d.beads.filter((b) => b.kind === "verify").map((b) => <line key={`s${b.event}`} x1={b.p[0]} y1={b.p[1]} x2={d.core[0]} y2={d.core[1]} stroke="currentColor" strokeWidth={0.8} opacity={depthOpacity(b.p[2]) * dim(b.ring)} />)}
        {d.beads.map((b) => {
          const e = journey.events[b.event];
          const label = `${fmtDate(e.t)} ${noteFor(history, e.h).split(/(?<=\.)\s/)[0]}`.trim();
          return (
            <g key={`b${b.event}`} className="orrery__bead" tabIndex={0} role="img" aria-label={label}
              onMouseEnter={() => setHover(b.event)} onMouseLeave={() => setHover(null)} onFocus={() => setHover(b.event)} onBlur={() => setHover(null)}
              onClick={() => setPicked(picked === b.ring ? null : b.ring)}>
              {beadShapes(b.kind, b.p[0], b.p[1], (1 - b.p[2] / 700) * beadScale(b.ring)).map((s, j) =>
                <ShapeEl key={j} s={s} opacity={depthOpacity(b.p[2]) * dim(b.ring)} />)}
              <circle cx={b.p[0]} cy={b.p[1]} r={9} fill="transparent" />
            </g>
          );
        })}
        {coreShapes(status, 9).map((s, i) => <ShapeEl key={`c${i}`} s={s} />)}
      </svg>
      {hovered && hoverBead && (
        <div className="orrery__tip" style={{ left: `${((hoverBead.p[0] + 120) / 240) * 100}%`, top: `${((hoverBead.p[1] + 120) / 240) * 100}%` }}>
          <time>{fmtDate(hovered.t)}</time>{noteFor(history, hovered.h) || hovered.kind}
        </div>
      )}
      {picked != null && (
        <ol className="hist orrery__list">
          {journey.events.slice(journey.rings[picked].from, journey.rings[picked].to).map((e, i) => (
            <li key={i}><time>{fmtDate(e.t)}</time>{noteFor(history, e.h) || e.kind}</li>
          ))}
          {journey.rings[picked].to === journey.rings[picked].from && <li><time>{STATUS_LABEL[journey.rings[picked].status ?? ""] ?? journey.rings[picked].status}</time>status set without a note</li>}
        </ol>
      )}
      <p className="orrery__hint mono muted">{journey.events.length} events · drag to turn · click a ring</p>
    </div>
  );
}
```

- [ ] **Step 2: CSS** (append to `site/app/globals.css`)

```css
.orrery svg { cursor: grab; }
.orrery svg:active { cursor: grabbing; }
.orrery__ring { cursor: pointer; }
.orrery__bead { cursor: pointer; outline: none; }
.orrery__bead:focus-visible circle:last-child { stroke: var(--ink); stroke-width: 1; fill: transparent; }
.orrery__tip { position: absolute; transform: translate(-50%, calc(-100% - 10px)); max-width: 240px; background: var(--paper); border: 1px solid var(--ink); padding: 6px 8px; font-size: 12px; line-height: 1.35; pointer-events: none; z-index: 2; }
.orrery__tip time { display: block; font-family: var(--mono); font-size: 11px; color: var(--muted); margin-bottom: 2px; }
.orrery__list { margin-top: 12px; }
@media (prefers-reduced-motion: reduce) { .orrery svg { cursor: default; } }
```

- [ ] **Step 3: Build, then check in a browser**

Run inside `site/`: `npm run build && npx serve out -l 3999` (or `python3 -m http.server 3999 -d out`).
Open `http://localhost:3999/p/meunier-stable-kneser-chromatic-number/` and confirm, in order: the figure turns slowly; dragging rotates it and stops the idle turn while held; hovering a bead shows a date and the ledger note; clicking a ring fades the others and lists its events below; Escape clears; with "reduce motion" enabled in the OS the figure is still but drag works. Open `http://localhost:3999/` and confirm each result row shows a 28px sigil before its title; open `/ledger/` and confirm local rows show a 22px sigil.
Stop the server.

- [ ] **Step 4: Run every test**

```bash
cd site && npm test && cd .. && .venv/bin/python -m pytest tests -q && .venv/bin/python scripts/lint_ledger.py | tail -1
```
Expected: vitest green, pytest all passed, lint `0 error(s)`.

- [ ] **Step 5: Commit**

```bash
git add site/components/Orrery.tsx site/app/globals.css
git commit -m "site: orrery rotates, drags, reveals notes on hover and isolates rings

Idle rotation and spinning unlocked rings only while on screen and the tab
is visible; still under prefers-reduced-motion; first frame server-rendered.

Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>"
```

---

### Task 7: Docs, push, pull request

**Files:**
- Modify: `docs/RUNNING.md` (website section: one paragraph), `CLAUDE.md` (the journey bullet: mention the site figures)

- [ ] **Step 1: Document**

In `docs/RUNNING.md`, in the website section, add:

```markdown
Every problem page carries an *orrery*, a rotating figure of the problem's research history (one ring per
status phase, events as beads, the status as the core), and every results/board row a small flat *sigil* of the
same events. Both are generated at build time from the `journey` field that `scripts/ledger.py status` writes
into `site/data/ledger.json` (`scripts/journey.py export_journey`); the geometry lives in `site/lib/sigil.ts`
and is tested with `npm test` inside `site/`.
```

In `CLAUDE.md`, extend the journey bullet:

```markdown
- `scripts/ledger.py journey [slug]` shows a problem's research history in the terminal; with no slug, a one-row-per-problem overview. The website draws the same history as an orrery (problem page) and a sigil (rows); `site/` tests: `npm test` in `site/`.
```

- [ ] **Step 2: Commit, push, open the PR**

```bash
git add docs/RUNNING.md CLAUDE.md
git commit -m "docs: orrery and sigil on the website

Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>"
git push -u origin orrery-visual
gh pr create --title "site: orrery and sigil, a graphical research history for every problem" --body "$(cat <<'EOF'
Every problem page gets a rotating 3D orrery of its research history (one gimbal ring per status phase, events as beads, verifier spokes, the status as the core; drag to turn, hover a bead for the note, click a ring to isolate it). Results and board rows get a small flat sigil of the same events.

- `scripts/journey.py export_journey` + `ledger.py export_site`: `journey` field per problem in `site/data/ledger.json`
- `site/lib/sigil.ts`: pure geometry, vitest (`npm test` in `site/`)
- `Sigil.tsx`, `Orrery.tsx`, `ShapeEl.tsx`; placement in results list, board, problem page
- texture and shape only, no hue; no graphics library; still under prefers-reduced-motion; paused off screen

Spec: docs/superpowers/specs/2026-12-04-orrery-visual-design.md. Plan: docs/superpowers/plans/2026-12-04-orrery-visual.md.

Tests: pytest all green, vitest green, `npm run build` renders every problem page.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
EOF
)"
```

---

## Self-review notes

- Spec coverage: alphabet (Task 3 shapes/strokes, Task 4 renderer), data (Tasks 1-2), geometry (Task 3), Sigil + placement (Task 4), Orrery drawing (Task 5), behaviour incl. reduced motion, visibility, SSR first frame, hover, isolate, Escape (Task 6), edge cases: missing journey → both components return null; unknown kind/status → fallbacks in `beadShapes`/`strokeFor`/`coreShapes`; >12 beads → 0.7 scale; empty final ring → the "status set without a note" row; tests (Tasks 1-3), docs (Task 7).
- Names used consistently: `export_journey`, `rings`, `draw_kind`, `LIVE_STATUSES`; `frame`, `noteFor`, `polyline`; `localJourneys`; `strokeFor`, `coreShapes`, `beadShapes`, `clockLayout`, `statusArcs`, `arcPath`, `ladderNotches`, `project`, `ring3`, `ringFrame`, `ringRadius`, `beadPoint3`, `depthOpacity`.
