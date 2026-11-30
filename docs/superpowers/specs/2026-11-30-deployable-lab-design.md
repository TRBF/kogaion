# Deployable research lab — design

Date: 2026-11-30. Status: approved by repo owner.

## Goal

Turn this repository into an agentic mathematics research lab that anyone can
clone, set up with one command, and run inside Claude Code to (a) hunt for open
problems autonomously or (b) attack one conjecture they bring. The methodology
(orchestrator prompt, agents, ledger) and the results (`problems/`, `ledger.jsonl`,
`STATUS.md`) stay in one repository; this repo is both the lab and its first
instance.

## Decisions already made

| question | decision |
|---|---|
| Deliverable shape | Claude Code lab repo (this repo). No separate template, no Agent SDK daemon. |
| Entry modes | Both: `/hunt` (autonomous loop) and `/attack <problem>` (user-supplied). |
| Repo weight | Rewrite history with git-filter-repo to drop `tools/gap` and dead >5 MB blobs; force-push. |

## Layout after the work

```
README.md                      public front door
CLAUDE.md                      session rules for any Claude Code run in this repo
ORCHESTRATOR.md                unchanged methodology prompt (paths made relative)
docs/METHODOLOGY.md            pipeline, statuses, verification levels, budget, dir contract (for humans)
docs/superpowers/specs/        this spec and later ones
setup.sh                       tiered installer + --check doctor
requirements.txt               pinned from current venv
tools/manifest.json            written by setup.sh --check; which tiers are present (gitignored)
scripts/ledger.py              existing
scripts/new_problem.py         NEW: scaffold problems/<slug>/statement.md + ledger CANDIDATE record
scripts/materialize.py, merge_discovery.py   existing, documented
.claude/agents/*.md            existing six agents; absolute paths removed; read tools/manifest.json
.claude/skills/hunt/SKILL.md   NEW: runs ORCHESTRATOR §8 loop
.claude/skills/attack/SKILL.md NEW: intake one problem, run §3, §5, §6
problems/, ledger.jsonl, STATUS.md, discovery/, lean/   unchanged
```

## Components

### README.md
Audience: a mathematician or engineer who has never seen the repo.
Sections, in order: one-paragraph what-this-is; the five honesty rules
(copied from ORCHESTRATOR §0, verbatim); scoreboard table generated from the
ledger (status, slug, one-line result, verification level, link); how the
pipeline works (ASCII diagram scout → lit-check → prioritize → solve/compute →
verify ×3 → formalize → writeup); quickstart (clone, `./setup.sh`, `claude`,
`/hunt` or `/attack`); cost and hardware expectations; the "needs human expert
review before any announcement" disclaimer; citing; license.

### CLAUDE.md
Short. On session start read ORCHESTRATOR.md, ledger (via `scripts/ledger.py
status`), STATUS.md, RESUME.md if present. Use `.venv/bin/python`. Never set a
status above what verification supports. Compute artifacts over 5 MB are not
committed. Subagent types and where their prompts live.

### Skills
`/hunt`: load ORCHESTRATOR.md, run the §8 loop until stopped. Accepts optional
argument: a source list to scout, or `resume` to pick up RESUME.md.

`/attack <input>`: input is a statement, a URL, or an arXiv id/section
reference. Steps: (1) if URL/arXiv, a `scout` fetches and records the verbatim
statement; if plain text, record it with source "user, <date>"; (2) run
`scripts/new_problem.py <slug> --source ... --statement-file ...`; (3) dispatch
`lit-checker` per §3; if ALREADY_SOLVED, stop and report; (4) score N, T; (5)
§5 solving under the §9 budget; (6) §6 verification for any claim; (7) update
ledger, regenerate STATUS.md, write writeup.tex if ≥ PARTIAL. Both skills are
thin pointers into ORCHESTRATOR.md; they do not restate the methodology.

### setup.sh
Bash, Linux first (macOS best-effort: same steps, Homebrew for gmp/readline).

| flag | installs | notes |
|---|---|---|
| (none) = core | `.venv` from `requirements.txt` (Python ≥ 3.12); clone+build cadical, kissat, drat-trim into `tools/`; nauty 2.8.9 into `tools/nauty2_8_9` | idempotent: skips what exists |
| `--lean` | elan; toolchain from `lean/OpenProblems/lean-toolchain`; `lake exe cache get`; `lake build` | ~8 GB |
| `--gap` | GAP 4.16.1 tarball from GitHub releases, sha256 check, `configure && make`, `BuildPackages.sh`, into `tools/gap`; `tools/gap.sh` wrapper already exists | ~1.7 GB |
| `--all` | core + lean + gap | |
| `--check` | no installs; probes each tool, prints a table, writes `tools/manifest.json` | always run at end of any install |

`tools/manifest.json` shape: `{"python": "...", "venv": true, "cadical": true,
"kissat": true, "drat-trim": true, "nauty": true, "lean": false, "gap": true,
"checked_at": "<iso>"}`. Agents `computer` and `formalizer` read it and, if a
needed tool is absent, say so in their report and use an alternative rather than
failing. The orchestrator does not dispatch `formalizer` when `lean` is false.

### Agent edits
- `computer.md`: replace absolute venv path with "the repo's `.venv/bin/python`
  (repo root = directory containing ORCHESTRATOR.md)"; mention manifest.
- `formalizer.md`: same for `lean/OpenProblems`; mention manifest.
- `tools/gap_install.md`: path made relative.
- No change to `model: opus`. README documents it as the cost knob.

### scripts/new_problem.py
`new_problem.py <slug> --title T --source S [--statement-file F | --statement
"..."] [--N n] [--T t]`. Creates `problems/<slug>/statement.md` from a template
(statement, source, citation, date recorded, known partial results: none yet),
creates `attempts/` and `compute/`, and upserts `{"slug", "title", "source",
"status": "CANDIDATE", "N", "T"}` through `ledger.py`. Refuses to overwrite an
existing problem directory.

### docs/METHODOLOGY.md
Prose for humans: the pipeline; each status label and what evidence it
requires; verification levels 6.1 to 6.4; the budget and stall policy; the
problem-directory contract (which files mean what); what "formal" means here
(Lean with `#print axioms`, or DRAT accepted by drat-trim, or independent
reimplementation); known failure modes (statement drift, already-known). Links
to ORCHESTRATOR.md as the operational source of truth.

### History rewrite
1. `pip install git-filter-repo` into the venv (or pacman), fresh mirror clone
   into the scratchpad.
2. Compute blob list: all blobs > 5 MB not reachable from HEAD's tree, plus
   everything under `tools/gap/` at any commit.
3. `git filter-repo --path tools/gap --invert-paths --strip-blobs-with-ids
   <list>` on the mirror; verify HEAD tree hash equals the pre-rewrite HEAD tree
   hash minus nothing (i.e., `git diff <old-head> <new-head> --stat` is empty).
4. Force-push `main` and tags. Re-clone `/home/trbf/c/conjecturesgobrr`
   (second working copy, no local changes) from the rewritten remote.
5. Record the rewrite date and the old/new head hashes in README's "repo
   history" footnote so people with stale clones know to re-clone.

## Testing
- Fresh clone into the scratchpad; `./setup.sh` (core) completes; `./setup.sh
  --check` reports core tools true, lean/gap false; `scripts/ledger.py status`
  regenerates STATUS.md identical to the committed one.
- `scripts/new_problem.py` on a throwaway slug creates the files and ledger
  record; second run refuses.
- Lean and GAP tiers: `--check` against the existing installs reports true;
  the install branches are exercised only up to the download step (dry-run
  flag `--dry-run` prints the commands).
- Skills: open `claude` in the repo; `/hunt` and `/attack` appear in the skill
  list; `/attack` with a known-solved toy statement reaches ALREADY_SOLVED.
- After history rewrite: `git diff old-head new-head --stat` empty; clone size
  under 400 MB.

## Out of scope
Web dashboard, provider abstraction, Docker image, separate template repo,
changing the orchestrator's methodology, re-running any mathematics.
