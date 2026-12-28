# Running the lab: install options, cost, permissions, website

Everything here used to live in the README. It is the operational detail
behind the three-step quickstart: how else you can install, what a run costs,
how to make long runs smoother, how the website is built, and one note about
the repository's history. The methodology itself is in
[`METHODOLOGY.md`](METHODOLOGY.md) and the exact operating prompt is
[`ORCHESTRATOR.md`](../ORCHESTRATOR.md).

## Install options

All four roads end with a lab in `~/kogaion`. The lab runs on Claude Code
today; Codex and other coding agents are planned.

**1. Paste one sentence into your coding agent (easiest, any OS).** Open the
agent anywhere and paste:

```
Install kogaion: fetch https://raw.githubusercontent.com/TRBF/kogaion/main/INSTALL.md and follow it.
```

The agent clones the lab, builds what your machine can build, verifies it,
and tells you what to type next. [`INSTALL.md`](../INSTALL.md) is written for
the agent, with notes for macOS, Linux, and Windows (native Git Bash or WSL2).

**2. As a Claude Code plugin.** Three commands inside Claude Code, from any
directory:

```
/plugin marketplace add TRBF/kogaion
/plugin install kogaion@kogaion
/kogaion:setup
```

After that `/kogaion:hunt` and `/kogaion:attack "<conjecture>"` work from
anywhere; they find the lab in `~/kogaion`. The plugin is the
[`plugin/`](../plugin/) directory of this repository.

**3. One shell line.**

```bash
curl -fsSL https://raw.githubusercontent.com/TRBF/kogaion/main/install.sh | bash     # Linux / macOS
irm  https://raw.githubusercontent.com/TRBF/kogaion/main/install.ps1 | iex           # Windows PowerShell (sets up WSL2)
```

`install.sh` accepts `--dir <path>`, `--lean`, `--gap`, `--all` and
`--no-setup`; re-running it inside an existing install updates it.

**4. From source.**

```bash
git clone https://github.com/TRBF/kogaion && cd kogaion
./setup.sh            # core: Python venv + cadical, kissat, drat-trim, nauty  (~5 min)
./setup.sh --lean     # optional: Lean 4 + Mathlib                              (~8 GB, ~15 min)
./setup.sh --gap      # optional: GAP 4.16 with packages                        (~1.7 GB, ~10 min)
./setup.sh --check    # see which tiers are present (writes tools/manifest.json)
```

### Optional tiers

Both are large and slow and neither is needed to start:

- `./setup.sh --lean` installs Lean 4 + Mathlib, needed for machine-checked
  proofs (the `formalizer` agent is not dispatched without it).
- `./setup.sh --gap` installs GAP, needed for group-theory computations.

Without a C compiler the installer skips the compiled solvers and the Python
tier still works (pysat bundles a CaDiCaL solver). Agents read
`tools/manifest.json`, skip strategies whose tool is not installed, and say so
in their reports.

### Requirements

Linux (macOS with Homebrew is best-effort; Windows via Git Bash or WSL2 as
described in `INSTALL.md`), Python 3.12 or newer, gcc, make, git, curl.

### Starting the lab

```bash
cd ~/kogaion
claude            # open your coding agent in the folder (Claude Code today; Codex and others coming)
```

Then, inside the agent:

- `/hunt` runs the autonomous loop: discover, lit-check, prioritize, solve,
  verify, repeat. `/hunt resume` works the generated `RESUME.md` (Backlog,
  Do first, Paused, Formalization backlog) top to bottom.
- `/attack <statement | URL | arXiv id>` skips discovery and runs lit-check,
  solve, and verify on one problem you bring.

With the plugin, the same commands are `/kogaion:hunt` and `/kogaion:attack`.

### Seeing what the lab has done

`scripts/ledger.py status` regenerates three files from `ledger.jsonl`:
`STATUS.md` (the public view), `RESUME.md` (the orchestrator's working
summary: operator priority, backlog flags, do-first list, paused and
formalization backlogs, top of queue) and `site/data/ledger.json`. None of
the three is edited by hand; `scripts/lint_ledger.py` fails on a hand-written
`RESUME.md`. Change the ledger instead, with `scripts/ledger.py upsert` and
the `note` / `next_step` fields.

`scripts/ledger.py journey` prints one row per problem that has more than two ledger
events: status glyph, status, slug, a strip of glyphs summarising its history, and the
event count. `scripts/ledger.py journey <slug-prefix>` prints that problem's full
timeline (scout, lit-check, solvers, verifiers, promotions, write-up, Lean) followed by
what exists under `problems/<slug>/` and its 6.1–6.4 verification ladder. Colour is
used only on a TTY; `--no-color`, `--full` (no truncation) and `--all` (include
single-event candidates) are the flags.

## What it costs

Each agent role runs on the cheapest model that can do its job (ORCHESTRATOR.md
section 7.1). `scout` and `computer` default to Sonnet. The lit-checker's TRIAGE pass
is dispatched on Sonnet. Everything that decides a status runs on Opus: the FULL
and NOVELTY lit-checks, solvers, the critic, every verifier and the formalizer. The
`model:` line in each `plugin/agents/*.md` file (symlinked into `.claude/agents/`)
is the default, and the orchestrator can override it per dispatch. Every dispatch
records `agent`, `model_used` and its tokens in the ledger: `scripts/ledger.py cost
[slug]` sums them, and STATUS.md shows tokens per active problem. Before moving a
role to a cheaper model, run `scripts/shadow_run.py` (section 7.1 rule 7). A
full solving round on one problem (one computer, three solvers, one critic) is
on the order of 1.5M subagent tokens, and the budget policy in
`ORCHESTRATOR.md` section 9 caps most problems at two rounds. Verification is
never budget-limited. The first results in the README were produced on a
16-core machine with 7 GB of RAM; long SAT sweeps run under `timeout`. Since
2026-11-30 compute and Lean agents run only on machines with 16 GB or more (see
Operating discipline below).

## Operating discipline

These rules apply to every machine that runs `/hunt` or `/attack` against
this repository's ledger; the orchestrator follows them without being asked.

- **One orchestrator at a time.** Only ONE orchestrator may run at a time on
  this ledger. Two concurrent runs produce conflicting `ledger.jsonl` appends
  and duplicate dispatches; stop one before starting another.
- **Pull before dispatching.** Before dispatching anything run
  `git pull --ff-only origin main`.
- **Commit after every problem-level event and push.** A status change, a
  subagent report landing under `problems/<slug>/`, a new `next_step`: each is
  committed and pushed before the next dispatch. If the push is rejected as
  non-fast-forward, `git pull --rebase` and retry; never force-push. If the
  push fails for authentication reasons, keep committing locally and continue;
  the operator pulls from that machine.
- **Compute needs memory.** Machines with less than 16 GB of RAM must not run
  `computer` or `formalizer` agents (Mathlib alone needs several GB; long SAT
  and GAP runs need more). Such a machine may still run the orchestrator,
  `scout`, `lit-checker`, `solver` and `verifier` roles that do not recompute.
- **Standing priorities live in the ledger, not in a file.** The operator sets
  one with

  ```bash
  scripts/ledger.py upsert '{"slug":"_operator","status":"POLICY","note":"<date>: <priority>"}'
  ```

  The newest five such notes appear at the top of the generated `RESUME.md`;
  nothing else is ever written to `_operator`. Hand-written notes files are
  not read by anyone and fail lint.
- **History rewrites are the human's call.** See the repo history note below;
  agents never rewrite history.

## Permissions during long runs

A multi-hour `/hunt` triggers many approval prompts in Claude Code's default
mode. The Claude Code docs describe how to pre-approve a project's own
commands (the lab's Python, `tools/`, `scripts/`, `git add` and `git commit`)
and the maths sites the lit-checker reads; that is your call and is not
shipped in this repo.

## Shared ledger (optional)

Labs can coordinate through a hosted shared ledger (claims, progress, accepted results). Nothing changes until you opt in:

    scripts/ledger.py register --api https://api.kogaion-lab.com --name "<your lab>" --accept-licence
    scripts/ledger.py sync            # push your outbox, pull others' claims into .kogaion/shared.json
    scripts/ledger.py status-shared   # who is working on what
    scripts/ledger.py pool erdos --source erdosproblems.com   # what other labs already scouted there
    scripts/ledger.py shared-check <slug>                     # does another lab's lit-check make ours unnecessary?
    scripts/ledger.py coverage erdosproblems.com "#1100"      # this lab has read the source up to here
    scripts/ledger.py submit <slug> --status SOLVED_FORMAL --summary "..." --theorem Full.Name

`register` opens GitHub's device flow: it prints a URL and a code, you approve in the browser, and the lab is tied
to your GitHub account (public profile only, no scopes). That identity is what the public leaderboard ranks
(https://kogaion-lab.com/leaderboard/); a lab registered before this existed links with `scripts/ledger.py link-github`.
Without `.kogaion/lab.toml` nothing is sent. Your local `ledger.jsonl` is never overwritten. What leaves your machine
on `sync`: OPEN/IN_PROGRESS/STALLED milestones, explicit submissions, newly scouted candidates that have a specific
source key (key, title, statement, source citation; no notes or scores), "do not work on this" verdicts with the
references behind them (ALREADY_SOLVED, KNOWN_RESULT, PARKED, AMBIGUOUS), and the source coverage you record. See
`docs/superpowers/specs/2026-12-01-shared-ledger-design.md` and `docs/superpowers/specs/2026-12-04-leaderboard-design.md`.

## Website

Live at https://kogaion-lab.com/. [`site/`](../site/) is a static
Next.js site (white, black, pixels) that presents the scoreboard, the
pipeline, and the install and run instructions. It is built from
`site/data/ledger.json`, which `scripts/ledger.py status` writes next to
`STATUS.md`, so the site is always in sync with the ledger. Every problem page carries an *orrery*, a rotating figure of the problem's research history (one ring per
status phase, events as beads, the status as the core), and every results/board row a small flat *sigil* of the
same events. Both are generated at build time from the `journey` field that `scripts/ledger.py status` writes
into `site/data/ledger.json` (`scripts/journey.py export_journey`); the geometry lives in `site/lib/sigil.ts`
and is tested with `npm test` inside `site/`. `site/data/shared.json` is the shared board (claims, accepted results and pending submissions from every lab), written every 15 minutes by `.github/workflows/shared-snapshot.yml`; when it is missing or older than 24 hours the site shows the local ledger only and the badge "shared board stale". The GitHub Actions
workflow in [`.github/workflows/pages.yml`](../.github/workflows/pages.yml)
rebuilds and publishes it to GitHub Pages on every push to `main`.

```bash
cd site && npm install && npm run build   # static export in site/out
```

On a fork: enable Pages with source "GitHub Actions" in the repository
settings, and set `NEXT_PUBLIC_BASE_PATH` in the workflow to
`/<your-repo-name>`.

## Repo history note

History was rewritten on 2026-11-30 to remove an accidentally committed GAP
install (`tools/gap`) and superseded raw compute outputs (old head `944a7e27`,
new head `283cd6f1`; every commit and the final tree are unchanged). Clones
made before that date must be re-cloned. Before the rewrite the pack was about
790 MB; `git count-objects -vH` shows the current size. If it grows again
(compute artifacts over 5 MB belong in `.gitignore`, with a regeneration note
in `compute/report.md`), any further history rewrite is the human's call.
