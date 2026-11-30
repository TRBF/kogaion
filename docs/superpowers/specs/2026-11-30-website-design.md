# Presentation website — design

Date: 2026-11-30. Status: approved by repo owner ("Build it").

## Goal
A static site that presents kogaion to someone who has never seen it: what it
is, what it has found, how it verifies, and exactly how to install and run it.
Hosted on GitHub Pages, rebuilt by GitHub Actions on every push to `main`. No database.

## Data flow
`scripts/ledger.py status` (run by the lab after every status change) writes
`site/data/ledger.json` alongside `STATUS.md`: `{generated, counts, order,
problems:[{slug,status,title,N,T,source_short,source,statement,
partial_results,lit_verdict,claimed_result,result_summary,verification_level,
blocked_on_human,updated,history}]}`. The site imports that file at build.
`.github/workflows/pages.yml` builds `site/` with `NEXT_PUBLIC_BASE_PATH=/kogaion`; `output: "export"`, `basePath` from that env.

## Visual direction (from the brief: white background, black items, pixels, Vercel-like, animations)
- Palette: `#ffffff` paper, `#000000` ink, `#666666` muted, `#e5e5e5` rule, no accent colour. Status is encoded by pixel texture, not hue.
- Type: Space Grotesk (display and body), Space Mono (eyebrows, data, code). Owner's brand font; replaced Geist on 2026-11-30.
- Grid: 8 px pixel unit everywhere; 1 px hard rules; zero border radius; no shadows, no gradients.
- Signature: the hero draws the lab's own 12×36 rectangle-free 5-colouring certificate (from `problems/rectangle-free-grid-5-coloring/compute/solutions/grid_12x36.txt`) as a pixel field, five colours mapped to five monochrome textures (solid, 75% dither, 50% dither, 25% dither, empty). Cells appear one at a time in solver order, then the caption states what it is and that Lean 4 checked it. This is the thesis: the lab's output is checkable objects.
- Other motion: status counters count up; scoreboard rows reveal on scroll; pipeline stages pulse in sequence; all under `prefers-reduced-motion`.

## Pages
- `/` — nav (kogaion · scoreboard · how it works · run it · GitHub); hero (headline, one paragraph, certificate canvas); counts strip; scoreboard table (status glyph, problem, result, verification, link to `/p/<slug>`); pipeline diagram; honesty rules; run it (install tiers with copy buttons, `/hunt`, `/attack`); cost and hardware; disclaimer footer with GitHub, STATUS.md, METHODOLOGY links.
- `/p/<slug>` — one static page per ledger record: title, status glyph, source, verbatim statement (rendered as text, LaTeX left inline as written), scores, lit verdict, claimed result, result summary, verification level, history timeline, links to `problems/<slug>/` on GitHub.
- `not-found` page in the same style.

## Status glyphs (8×8 pixel patterns)
SOLVED_FORMAL full black square; SOLVED_INFORMAL black square with white centre pixel; PARTIAL left half black; UNVERIFIED checker 50%; OPEN hollow square; IN_PROGRESS hollow with centre dot; STALLED diagonal hatch; CANDIDATE single centre pixel; KNOWN_RESULT/ALREADY_SOLVED outline with inner X; REJECTED X; AMBIGUOUS/SKIPPED/POLICY dotted outline.

## Deployment
GitHub Pages, source "GitHub Actions". Superseded the original Vercel plan on 2026-11-30 at the owner's request. Live at https://trbf.github.io/kogaion/.

## Out of scope
Search, dark mode, analytics, CMS, database, per-attempt pages, rendering LaTeX.
