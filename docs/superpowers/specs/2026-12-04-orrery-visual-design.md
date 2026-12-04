# Orrery: a graphical research history for every problem

Date: 2026-12-04. Status: approved design, ready for an implementation plan.

## Goal

Show how each problem was attacked as a figure, not as text, on kogaion-lab.com. Two figures share one
visual alphabet:

- the **orrery**: a rotating 3D figure on each problem page (`/p/<slug>/`), one gimbal ring per phase
  of the history, events as beads, the status as the core;
- the **sigil**: a small flat static badge (the "clock" layout of the same events) next to the title
  of each problem in the results list on the front page and in the rows of the ledger page.

Words appear only on interaction (hover a bead, click a ring). The site's rule stands: status is encoded by
texture and shape, never by hue.

Out of scope: a front-page wall of orreries, a sigil stamp in PDFs or archive PRs, a terminal rendering.

## The alphabet

Events come from `scripts/journey.py` (already on main), which classifies every ledger line of a problem into
one of `scout, litcheck, novelty, compute, solve, verify, promote, writeup, lean, session, other`.
For drawing, `scout`/`litcheck`/`novelty` collapse to **lit**, `session` becomes **break**, and `promote`
(like any kind without its own bead) draws as **other**; a status change without a note is not a bead (it
moves the status ring instead).

| kind | bead |
|---|---|
| lit | small open circle |
| compute | open square |
| solve (an attempt or claim) | open triangle, point up |
| verify | filled disc, plus a straight spoke to the core |
| writeup | filled diamond |
| lean | filled lozenge (tall diamond) |
| break (session shutdown/resume) | short diagonal tick |
| other | dot |

| status | stroke of its ring segment | core glyph |
|---|---|---|
| CANDIDATE, LITCHECK | hairline | small open circle |
| OPEN, IN_PROGRESS | medium, dash 4 2 | open circle, left half lightly filled |
| UNVERIFIED | medium, dash 1 3 | open circle with a centre dot |
| PARTIAL, SOLVED_INFORMAL | thick solid | right half filled (PARTIAL) / filled disc (SOLVED_INFORMAL) |
| SOLVED_FORMAL | thickest solid | filled disc inside a second ring |
| STALLED, SKIPPED, REJECTED, POLICY | thin, dash 6 6 | open circle with a diagonal slash |
| ALREADY_SOLVED, KNOWN_RESULT | hairline | open circle with a small inner ring |
| AMBIGUOUS | hairline, dash 2 2 | open circle with a dot |
| PARKED | hairline, dash 2 6 | open circle |

Ladder (ORCHESTRATOR §6.1–6.4): four notches on the outer ring at the cardinal points, starting at the top
and going clockwise: 6.1, 6.2, 6.3, 6.4. `done` = thick notch, `partial` = thin notch, otherwise none.

## Data

`scripts/ledger.py export_site` adds one field per problem to `site/data/ledger.json`:

```json
"journey": {
  "events": [{"t": "2026-11-27T14:58:09+00:00", "kind": "lit", "status": "CANDIDATE", "h": 0}, ...],
  "rings":  [{"status": "CANDIDATE", "from": 0, "to": 1, "locked": true}, ...],
  "ladder": {"6.1": "done", "6.2": "done", "6.3": "done", "6.4": "none"}
}
```

- `events` are the problem's note-bearing ledger lines in order, one per line, kinds collapsed as above (a
  note classified `promote` is a bead of kind `other`, its note hoverable); status-only lines (no note)
  produce no event. `status` is the status in force after the event. `h` is the index of the matching entry in the
  problem's existing `history` array (the note lives there once; the type allows `null`, but since only
  note-bearing lines become events, every exported event has an index).
- `rings` groups events into phases. A new ring starts at every change of status; `from` is inclusive and
  `to` exclusive over `events`. `locked` is true when a later ring exists, or when the problem's current
  status is settled: anything other than CANDIDATE, LITCHECK, OPEN, IN_PROGRESS, UNVERIFIED. Hence a live
  problem has exactly one unlocked ring, its last one, and every finished problem is fully locked.
- `ladder` is the journey module's `parse_ladder` result for the record's `verification_level`; it is the
  same dictionary the journey CLI prints.
- A problem with a single ledger line yields one event, one ring and the ladder; it must still draw as a
  deliberate figure (one ring, one bead, the core).

The grouping lives in `scripts/journey.py` as `rings(events, current_status)` and `export_journey(journey)`,
so the CLI and the site share one definition. `export_site` calls it with the same `load_events()` lines the
CLI uses. No other ledger field changes.

## Geometry (shared, `site/lib/sigil.ts`)

Pure TypeScript, no React, no DOM:

- `beadPath(kind, x, y, scale)`: SVG path/shape data for each bead kind.
- `corePaths(status, r)`: the core glyph as a list of primitive shapes.
- `strokeFor(status)`: `{width, dash}` for ring segments.
- `clockLayout(events, R)`: for the flat sigil, angle = index / count around the circle starting at the top,
  radius by kind (lit outermost, then other, compute, break, solve, verify, writeup, lean innermost).
- `statusArcs(events, R)`: the outer ring as arcs, one per run of equal status, styled by `strokeFor`.
- `ladderNotches(ladder, R)`.
- `project(point, yaw, tilt)`: rotate about Y by `yaw`, tilt about X, weak perspective; returns
  `[x, y, depth]`. `ring3(radius, axisTilt, spin, steps)`: points of a tilted, spun ring in 3D.
- `ringFrame(ringIndex)`: the fixed per-ring axis tilt (a small table, so the figure is deterministic).

## Sigil component (`site/components/Sigil.tsx`)

Server component. Props `{ journey, status, size }`. Renders one `<svg>` with `viewBox="-112 -112 224 224"`:
status arcs, ladder notches, the event path (`clockLayout` points joined in order), verifier spokes, beads,
core. `aria-hidden` plus a `<title>` with "research history" and the status label. Default size 28px.

Placed before the title in the results list on the front page (`site/app/page.tsx`, each `.found` row) and in
each row of the ledger page, immediately after the existing status `Glyph`.

## Orrery component (`site/components/Orrery.tsx`)

Client component (`"use client"`). Props `{ journey, status, history, size }` where `history` is the problem's
existing notes array. Renders one `<svg>`, default 280px square, `viewBox="-120 -120 240 240"`.

Drawing, per frame:

1. For each ring `k` (innermost first, radius grows with `k`), compute `ring3(r_k, ringFrame(k), spin_k)`,
   project, and draw as a polyline. Depth cue: opacity falls with depth. Locked rings use `strokeFor(status)`
   of the ring's status. The unlocked ring uses a hairline dash `3 3` and `spin_k` advances with time; locked
   rings have a constant spin.
2. Beads: the ring's events spaced evenly around it, projected, drawn with `beadPath`, scaled slightly by
   depth. Verify beads draw a spoke to the centre.
3. Core at the centre with `corePaths(status)`.
4. Whole-figure yaw = idle rotation + drag offset.

Behaviour:

- Idle rotation about 0.35 rad/s. Pointer drag (mouse and touch, via pointer events) adds yaw; dragging
  stops idle rotation until release.
- `prefers-reduced-motion: reduce`: no animation loop; a single static frame; drag still works.
- The loop runs only while the SVG is on screen (IntersectionObserver) and the document is visible.
- The first frame is rendered during server rendering with yaw 0, so the figure exists without JavaScript.
- Hover (or focus) a bead: a small tooltip with the event date and the note from `history[h]`. Beads are
  focusable (`tabIndex=0`, `role="img"`, `aria-label` = date and the note's first sentence).
- Click a ring (or its beads): the other rings and beads drop to 15% opacity and a list of that ring's events
  (date and note) appears under the figure; clicking again or pressing Escape clears it. The list reuses the
  History list's styling (`ol.hist`).

Placed at the top of the right column of the problem page (`site/app/p/[slug]/page.tsx`), above the Scores
block, inside its own `.block` with no heading. The History block below it stays.

## Errors and edge cases

- Missing or unparsable timestamps: order is ledger order; tooltips show the raw string or nothing.
- Unknown kind or status strings: drawn as `other` / hairline ring with a plain open-circle core. Never throw.
- `journey` absent from a problem (older JSON during a partial deploy): both components render nothing.
- Very long histories (the longest today is 16 lines): beads shrink to keep spacing; at more than 12 beads on
  one ring the ring's beads are drawn at 70% scale.

## Testing

- Python (`tests/test_journey_rings.py`): ring boundaries on status change; `locked` for a live problem
  (last ring unlocked), for a finished one (all locked), for a single-line problem; `h` indices line up with
  `history`; status-only promotions produce no bead but move the status; `export_site` writes `journey` for every
  problem and the CLI output is unchanged.
- TypeScript (`site/lib/sigil.test.ts`, vitest, run with `npm test` inside `site/`): `clockLayout` angles and
  radii, `statusArcs` run detection, `strokeFor` fallback for unknown status, `project` of known points,
  `ringFrame` determinism.
- The pages workflow already runs `npm run build`, which type-checks both components and renders every
  problem page, including the single-line ones.

## Non-goals and constraints

- No graphics library; SVG and about 60 lines of projection code.
- Hue is never used for meaning. The hover highlight may use the site's existing accent.
- No change to the ledger format, STATUS.md, RESUME.md or the journey CLI's output.
