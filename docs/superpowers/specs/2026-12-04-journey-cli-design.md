# Journey: a CLI view of one problem's research history

Date: 2026-12-04. Status: approved design, awaiting implementation plan.

## Goal

Make the lab's research visible in the terminal. The chosen view is the
**per-problem journey**: the whole life of one problem as a timeline, from
the scout's discovery through lit-check, solver attempts, verifier reports,
status promotions, write-up and Lean, followed by a summary of what exists on
disk for that problem. A no-argument form gives a one-row-per-problem
overview so the user can see which journeys exist and pick one.

Non-goals: no interactive TUI, no writes to the ledger, no site changes, no
live monitoring of a running hunt.

## Command

```
scripts/ledger.py journey                  # overview: one row per problem with > 2 events
scripts/ledger.py journey --all            # overview including single-event candidates
scripts/ledger.py journey <slug-prefix>    # full timeline for one problem
scripts/ledger.py journey <slug> --full    # do not truncate notes to terminal width
scripts/ledger.py journey ... --no-color   # force plain output
```

Resolution of `<slug-prefix>`: exact slug wins; otherwise a unique prefix
match; otherwise a unique substring match. An ambiguous match prints the
candidates and exits 1. An unknown slug exits 1 with a message.

Colour is used only when stdout is a TTY and `--no-color` is absent and the
`NO_COLOR` environment variable is unset. Width comes from
`shutil.get_terminal_size()` with an 80-column fallback.

## Architecture

New module `scripts/journey.py`, standard library only (Python 3.14 in the
venv; nothing outside the stdlib). `scripts/ledger.py` gains a `journey`
subcommand that parses flags and calls into the module. `ledger.py` also
gains `load_events()`, which returns the raw ledger lines in file order,
each with its own `status` (where present), `t` and `note`. `load()` is
unchanged; it merges fields and would lose the per-line status that the
timeline needs.

### Model

```
Event(t: str, kind: str, status: str | None, text: str)
Journey(slug, status, title, N, T, events: list[Event], artifacts: Artifacts | None)
Artifacts(attempts: list[str], verifications: list[(filename, verdict)],
          lean: 'yes' | 'partial' | 'none' | 'wip', lean_detail: str,
          writeup: str, compute_dirs: list[str], ladder: dict)
```

`build_journey(slug, lines, problem_dir) -> Journey`

- `events` come from the raw lines for that slug, in file order (the file is
  append-only and timestamps are monotone within a slug). Every line with a
  non-empty note yields one event. A line with a status but no note yields
  an event of kind `promote` with text equal to the status.
- `status` on an event is that line's status field, or `None` when the line
  carried only a note.
- `kind` is chosen by `classify(note) -> kind`: an ordered list of
  `(regex, kind)` pairs tested against the first 40 characters of the note,
  case-insensitive, first match wins, in the order of this table:

  | kind | phrases |
  |---|---|
  | scout | `discovered by scout`, `scout flagged`, `proof written by scout` |
  | litcheck | `lit-check`, `litcheck`, `lit check` |
  | novelty | `novelty` |
  | compute | `computer`, `computation`, `gap round`, `drat-instance`, `\bsat\b` |
  | solve | `solver`, `attempt`, `round` at the start of the note (compute patterns are tested first, so `gap round` and `computer round` are compute) |
  | verify | `verifier`, `verification`, `lemma verifier`, `verifiers`, `critique` |
  | promote | `promoted to`, `upgraded to`, `downgraded to` |
  | writeup | `writeup`, `write-up` |
  | lean | `lean`, `formaliz`, `6.4` |
  | session | `session`, `ledger bookkeeping`, `ledger lint`, `merged from` |
  | other | anything else |

  The table is data at module top level so it can be extended without
  touching the renderer.

- `artifacts` is read from `problems/<slug>/` when that directory exists:
  - `attempts`: sorted basenames of `attempts/*.md` without extension.
  - `verifications`: every `verification*.md`, with `verdict` = the first
    line matching `fidelity|verdict` (stripped of leading `#` and bold
    markers, cut at 60 chars), or `''` when none.
  - `lean`: the ledger record's `lean` field if present (`yes`, `partial`,
    `none`). Otherwise `yes` if a `.lean` file and `MANIFEST.json` both
    exist, `wip` if the `lean/` directory exists with any files, `none`
    otherwise. `lean_detail`: the theorem names from `MANIFEST.json` when
    present, else the file list cut to one line.
  - `writeup`: `pdf N pp` when `writeup.pdf` exists and `pdfinfo` is on
    PATH and succeeds; `pdf` when it exists but pages are unknown; plus
    `tex` when `writeup.tex` exists; `''` when neither.
  - `compute_dirs`: direct subdirectories of `compute/`, plus
    `verification_compute`, `verify_indep` and similar top-level
    directories whose names start with `verif`.
  - `ladder`: parsed from the record's `verification_level` text. For each
    of `6.1`, `6.2`, `6.3`, `6.4`: `'done'` when the text after that marker
    (up to the next `6.x` marker or `;`) contains any of
    `MATCHES|CORRECT|NEW|COMPLETE|FAITHFUL|VERIFIED|pass`, `'partial'` when
    it contains `PARTIAL|in progress|partial`, `'none'` when it contains
    `not attempted|not applicable|none|no Lean`, and `'unknown'` when the
    marker is absent. A `verification_level` beginning `shared ledger:` is
    parsed the same way and additionally maps `Lean kernel build pass` to
    6.4 done. For 6.3 the count of independent verifiers is the number of
    `verification*.md` files that are not the Lean fidelity check, shown as
    repeated glyphs (max 3).

### Rendering

`render_journey(j, width, color) -> str` and
`render_overview(journeys, width, color) -> str`. Both return strings; the
CLI prints them. No ANSI codes are emitted when `color` is false.

Timeline row format (columns are fixed so rows align):

```
MM-DD HH:MM  G  STATUS       text
```

- Date is printed once per day; subsequent rows that day show spaces in the
  date columns. Times are UTC, taken from the ledger `t` field.
- `G` is the glyph for the row. When the line changed the status, the glyph
  is the status glyph; otherwise it is the kind glyph.
- `STATUS` is the new status, left-aligned in 12 columns, or blank when the
  line did not set one. Kind-only rows indent the text by two columns under
  a `│` rail so the eye reads promotions as the spine and reports as leaves.
- `text` is the note, with the kind's leading label removed when redundant
  (`Verifier 1: CORRECT (95%)...` stays as is; `discovered by scout` becomes
  the source_short). Truncated to the remaining width with `…` unless
  `--full`.

Glyphs:

| status | glyph | colour |
|---|---|---|
| CANDIDATE, LITCHECK | ○ | dim |
| OPEN, IN_PROGRESS | ◐ | blue |
| UNVERIFIED | ◑ | yellow |
| PARTIAL, SOLVED_INFORMAL | ● | green |
| SOLVED_FORMAL | ★ | bright green |
| STALLED, SKIPPED, REJECTED, POLICY | ✗ | red |
| ALREADY_SOLVED, KNOWN_RESULT, AMBIGUOUS | ⊘ | magenta |

| kind | glyph |
|---|---|
| scout | ⌕ |
| litcheck | ⌕ |
| novelty | ⌕ |
| solve | ∑ |
| compute | ⚙ |
| verify | ✓ |
| promote | (status glyph) |
| writeup | ✎ |
| lean | ◇ (◆ when the record has lean: yes) |
| session | ‖ |
| other | · |

Header: `slug` in bold, then `STATUS · N=.. T=.. prio=..` and the
`source_short`. Footer `ON DISK  problems/<slug>/` with one line each for
attempts, verification, lean, writeup, compute, then a `LADDER` line
`6.1 ● 6.2 ● 6.3 ●●● 6.4 ○` where `●` is done, `◐` partial, `○` none, `?`
unknown. When the problem directory does not exist the footer is replaced by
`ON DISK  (no problems/<slug>/ directory)`.

Overview row format:

```
G  STATUS       slug-truncated-to-fit              glyph-strip  N ev
```

The glyph strip is the sequence of row glyphs for that journey in order,
which lets the eye compare shapes (a long ✓✓✓ run before ● is a well-checked
result; a ◑ with nothing after it is a stuck one). Rows are sorted by
`ledger.ORDER` then slug. Without `--all`, only problems with more than two
events are listed, and a final line says how many single-event candidates
were hidden.

## Error handling

- Missing `ledger.jsonl`: exit 1 with a message.
- Malformed JSON line: skipped with a warning on stderr, as the lint script
  already does; the journey is built from the remaining lines.
- `pdfinfo` missing or failing: writeup shown without a page count.
- Unreadable `verification*.md`: listed with verdict `(unreadable)`.
- Width under 60 columns: truncation still applies; nothing wraps.

## Testing

`tests/test_journey.py`:

1. `classify` on a table of real note openings from the current ledger maps
   to the expected kinds (one assertion per kind).
2. `parse_ladder` on three real `verification_level` strings (a full 6.1–6.4
   case, a `shared ledger:` case, a case with `6.4 not attempted`).
3. `build_journey` on a fixture ledger written to `tmp_path` with four lines
   for one slug (CANDIDATE, LITCHECK, note-only verifier, PARTIAL) and a
   fixture problem directory holding one attempt, one verification file and
   an empty `lean/` dir: assert event count, kinds, statuses, `lean == 'wip'`.
4. `render_journey` with `color=False` on that fixture: assert the date is
   printed once, the status column holds `PARTIAL`, the `✓` glyph appears,
   and no `\x1b` byte is present.
5. `render_overview` hides single-event problems unless `--all`.
6. Subprocess: `ledger.py journey behague --no-color` exits 0 and contains
   `PARTIAL` and `ON DISK`; `ledger.py journey kourovka` exits 1 and lists
   more than one candidate; `ledger.py journey` exits 0 and includes
   `kamatchi-arumugam-distance-antimagic`.

Fixture-based tests set `ledger.LEDGER` to the temp file so they do not
depend on the live ledger; the subprocess tests do depend on it, as the
existing scoreboard test already does.

## Documentation

- `scripts/ledger.py` docstring: three new usage lines.
- `CLAUDE.md`: after the entry-points line, one line:
  "`scripts/ledger.py journey [slug]` shows a problem's history in the
  terminal."
- `docs/RUNNING.md`: a short subsection with one example invocation.
