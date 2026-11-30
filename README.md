# kogaion

**Solve maths on your own machine.** https://trbf.github.io/kogaion/

kogaion is an AI research lab you run yourself. It finds open math problems, or takes one you give it, then searches, computes, proves, and tries to break its own proof before it tells you anything. No PhD required.

**Easiest, any OS.** Open Claude Code (or another coding agent) anywhere and paste:

```
Install kogaion: fetch https://raw.githubusercontent.com/TRBF/kogaion/main/INSTALL.md and follow it.
```

The agent clones the lab, builds what your machine can build, verifies it, and tells you what to type next. [`INSTALL.md`](INSTALL.md) is written for the agent, with notes for macOS, Linux, and Windows (native Git Bash or WSL2).

**Or as a Claude Code plugin.** Three commands inside Claude Code, from any directory:

```
/plugin marketplace add TRBF/kogaion
/plugin install kogaion@kogaion
/kogaion:setup
```

After that `/kogaion:hunt` and `/kogaion:attack "<conjecture>"` work from anywhere; they find the lab in `~/kogaion`.

**Or one shell line.**

```bash
curl -fsSL https://raw.githubusercontent.com/TRBF/kogaion/main/install.sh | bash     # Linux / macOS
irm  https://raw.githubusercontent.com/TRBF/kogaion/main/install.ps1 | iex           # Windows PowerShell (sets up WSL2)
```

Either way you end up with `~/kogaion`. Then:

```bash
cd ~/kogaion
claude            # open your coding agent in the folder (Claude Code today; Codex and others coming)
```

Optional tiers, large and slow: `./setup.sh --lean` (Lean 4 + Mathlib, for machine-checked proofs) and `./setup.sh --gap` (GAP, for group theory). Without a C compiler the installer skips the compiled solvers and the Python tier still works.

Then, inside the agent: `/hunt` to let it find and attack open problems on its own, or `/attack "<your conjecture>"` to hand it one.

> **Every result is machine-generated and needs review by a human expert before it is announced, cited, or believed.** The lab's job is to make that review cheap: each result ships with its exact source statement, the full attempt history, reproducible code, independent verifier reports, and, where marked, a kernel-checked Lean proof or a DRAT certificate.

## Honesty rules

These are the first lines of the orchestrator prompt and override everything else.

1. **A false "solved" is the worst possible outcome.** It is far worse than solving nothing. LLM-generated proofs of open problems are wrong by default. Treat every claimed proof as wrong until it survives verification.
2. **Statement drift is the #1 failure mode.** Before marking anything solved, confirm that the exact statement proved is the original open problem, not a special case, a weaker variant, a misread quantifier, a different normalization, or a "for sufficiently large n" version of an "all n" claim. If it is a special case, label it PARTIAL.
3. **"Already known" is the #2 failure mode.** Many "open" problems in lists were solved years ago and the list was never updated. Check thoroughly before and after solving.
4. Never phrase a result more strongly than its verification status supports. Never delete or downgrade evidence of a failure to make the ledger look better.
5. If you are unsure, the status is `UNVERIFIED`, not `SOLVED`.

## Results so far

<!-- scoreboard:start -->
| status | problem | result | verification |
|---|---|---|---|
| SOLVED_FORMAL | [`lattice-sensitivity-zd-colorings`](problems/lattice-sensitivity-zd-colorings/) | PROVED (exactly as stated): Boppana arXiv:1207.1824 Conjecture 1 (attributed to Aaronson) -- there exist constants c, k such that every nontrivial 2-colouring C of Z^d (origin red, a blue point on each axis) satisfies d  | Lean 4, 0 sorry |
| PARTIAL | [`barat-non-nested-matching-ordered-ramsey`](problems/barat-non-nested-matching-ordered-ramsey/) | Barat-Gyarfas-Toth Conjecture 2.5 (R(n) = 3n-1 for monochromatic non-nested n-matchings in 2-coloured ordered K_m) verified for n = 4, 5, 6, 7: R(4)=11, R(5)=14, R(6)=17, R(7)=20, each with an explicit lower-bound colour | DRAT certificates + independent verifiers |
| PARTIAL | [`behague-hypercube-connected-1-factorization-r-d`](problems/behague-hypercube-connected-1-factorization-r-d/) | r(d) = 3 for every 3 <= d <= 54 (previously known only for d = 3, 4, 6): there is a 1-factorization of Q_d in which every 3 perfect matchings have connected union | independent verifiers |
| PARTIAL | [`hahn-rainbow-connection-dirac-rc2`](problems/hahn-rainbow-connection-dirac-rc2/) | Caro-Lev-Roditty-Tuza-Yuster Problem 4.3 / Hahn: every non-complete graph with delta >= ceil(n/2) has rc = 2 for all n <= 12 (exhaustive; n <= 11 independently re-verified by a second exact solver; n = 12 (495,369,039 gr | DRAT certificates + independent verifiers |
| PARTIAL | [`intersecting-triangulations-ekr`](problems/intersecting-triangulations-ekr/) | Kalai-Meagher conjecture holds for N = 10: every intersecting family of triangulations of a convex 10-gon has at most C_7 = 429 members, and the only maximum families are the 10 ear-stars (Ellis uniqueness version) | DRAT certificates + independent verifiers |
| PARTIAL | [`kardos-strong-6-edge-colouring-truncated-cubic`](problems/kardos-strong-6-edge-colouring-truncated-cubic/) | Kardos question (chi_s(T(G)) = 6 for every simple cubic G): verified for all 7,875,918 connected simple cubic G with n <= 22 and all bridged G with n <= 24 (previously: bases <= 4 vertices) | independent verifiers |
| PARTIAL | [`kourovka-21-130-sun-distinct-cyclic-sums`](problems/kourovka-21-130-sun-distinct-cyclic-sums/) | Sun conjecture (Kourovka 21.130) proved in new cases: (R1) all \|A\| <= 9 in every finite abelian group of odd order (exhaustive universal relation-pattern certificate up to S_n symmetry: 5,096 orbits at n=8, 212,775 at  | independent verifiers |
| PARTIAL | [`rectangle-free-grid-5-coloring`](problems/rectangle-free-grid-5-coloring/) | Four previously open grid sizes (11x36, 11x37, 11x38, 12x36) admit rectangle-free 5-colourings (explicit certificates); hence the max 5-colourable width for 12 rows is exactly 36, and G_{12,37}, G_{13,36} (and transposes | Lean 4 certificates |
<!-- scoreboard:end -->

`SOLVED_FORMAL` means the full statement is proved and kernel-checked in Lean 4 with Mathlib. `PARTIAL` means a verified result weaker than the full statement: a finite range, a special case, or a bound. The full ledger, including the active queue, stalled problems and rejected attempts, is in [STATUS.md](STATUS.md). Regenerate this table with `.venv/bin/python scripts/ledger.py readme`.

## How it works

```
 sources ──> scout ──> lit-checker ──> score N×T ──> queue
                                                      │
                 ┌────────────────────────────────────┘
                 v
        computer ∥ solver ∥ solver ∥ solver ──> critic ──> no claim? ──> STALLED / OPEN
                                                  │
                                              claim
                                                  v
        statement fidelity ──> novelty re-check ──> three adversarial verifiers
                                                              │
                                                      all fail to break it
                                                              v
                                   formalizer (Lean 4 / DRAT / independent reimplementation)
                                                              v
                                            ledger status + STATUS.md + writeup.tex
```

Six agent roles, each a Markdown prompt in `.claude/agents/`:

- **scout** finds candidate problems in curated sources and records statements verbatim.
- **lit-checker** decides whether a problem is still open, logging every query. Defaults to suspicion.
- **solver** attacks with one assigned strategy, every step written out, gaps marked.
- **computer** does the experiments: small cases, SAT, CP-SAT, counterexample search, exact arithmetic, saved reproducible code.
- **verifier** is told the proof is wrong and hunts for the error. Three of them, independently, before anything counts.
- **formalizer** writes the Lean 4 proof or checks the certificate.

The orchestrator (your Claude Code session) plans, dispatches, and keeps the ledger. It never does the mathematics itself. Read [docs/METHODOLOGY.md](docs/METHODOLOGY.md) for the human explanation and [ORCHESTRATOR.md](ORCHESTRATOR.md) for the exact operating prompt.

## Quickstart

```bash
git clone https://github.com/TRBF/kogaion && cd kogaion
./setup.sh            # core: Python venv + cadical, kissat, drat-trim, nauty  (~5 min)
./setup.sh --lean     # optional: Lean 4 + Mathlib                              (~8 GB, ~15 min)
./setup.sh --gap      # optional: GAP 4.16 with packages                        (~1.7 GB, ~10 min)
./setup.sh --check    # see which tiers are present (writes tools/manifest.json)
claude                # open Claude Code in the repo
```

Then, inside Claude Code:

- `/hunt` runs the autonomous loop: discover, lit-check, prioritize, solve, verify, repeat. `/hunt resume` picks up interrupted work from `RESUME.md`.
- `/attack <statement | URL | arXiv id>` skips discovery and runs lit-check, solve, and verify on one problem you bring.

Requirements: Linux (macOS with Homebrew is best-effort), Python 3.12 or newer, gcc, make, git, curl. Agents skip strategies whose tool is not installed and say so in their reports.

## What it costs

Agents run on Claude Opus by default; the `model:` line in each `.claude/agents/*.md` file is the knob. A full solving round on one problem (one computer, three solvers, one critic) is on the order of 1.5M subagent tokens, and the budget policy in ORCHESTRATOR.md section 9 caps most problems at two rounds. Verification is never budget-limited. The results above were produced on a 16-core machine with 7 GB of RAM; long SAT sweeps run under `timeout`.

## Repository layout

| path | what it is |
|---|---|
| `ORCHESTRATOR.md` | the operating prompt: discovery, lit-check, scoring, solving, verification, budget |
| `plugin/agents/` | the six agent prompts (symlinked into `.claude/agents/`) |
| `plugin/skills/` | `setup`, `hunt`, `attack`: the entry points (symlinked into `.claude/skills/`); `plugin/` is also the Claude Code plugin |
| `CLAUDE.md` | rules every Claude Code session in this repo follows |
| `scripts/ledger.py` | ledger upsert, `STATUS.md` and README scoreboard generation |
| `scripts/new_problem.py` | scaffold a user-supplied problem (used by `/attack`) |
| `scripts/doctor.py` | tool probe; writes `tools/manifest.json` |
| `setup.sh` | tiered installer |
| `problems/<slug>/` | per-problem statement, lit-check, attempts, compute, verification, Lean, write-up |
| `ledger.jsonl` | append-only record of every status change |
| `STATUS.md` | generated summary: counts, results, queue, failures |
| `discovery/` | raw scout output |
| `lean/OpenProblems/` | Lean 4 project (Mathlib) holding the formal proofs |
| `tools/` | cadical, kissat, drat-trim, nauty, GAP (untracked installs) |
| `docs/` | methodology, design specs, plans |
| `site/` | presentation website (Next.js static export), built from `site/data/ledger.json` |

## Reproducing a result

1. Run `./setup.sh` (add `--lean` for the Lean proofs, `--gap` for group-theory computations).
2. Open `problems/<slug>/compute/report.md`; it records exactly what was computed and the command to rerun it. Outputs over 5 MB are not committed and the report says how to regenerate them.
3. Read `problems/<slug>/verification.md` for the verifier reports, and run `lake build` in `lean/OpenProblems` to re-check every Lean proof.

## Website

Live at **https://trbf.github.io/kogaion/**. [`site/`](site/) is a static Next.js site (white, black, pixels) that presents the scoreboard, the pipeline, and the install and run instructions. It is built from `site/data/ledger.json`, which `scripts/ledger.py status` writes next to `STATUS.md`, so the site is always in sync with the ledger. The GitHub Actions workflow in `.github/workflows/pages.yml` rebuilds and publishes it to GitHub Pages on every push to `main`.

```bash
cd site && npm install && npm run build   # static export in site/out
```

On a fork: enable Pages with source "GitHub Actions" in the repository settings, and set `NEXT_PUBLIC_BASE_PATH` in the workflow to `/<your-repo-name>`.

## Contributing

If your lab proves something, fork, keep the whole problem folder (statement, attempts, compute report, verifier reports, write-up, Lean or certificates), and open a pull request with one problem per PR. CI runs the tests and `scripts/lint_ledger.py`, which refuses any status the files do not support; a maintainer reads the verification reports before merge. Details in [CONTRIBUTING.md](CONTRIBUTING.md). Unsure? Submit it as `UNVERIFIED`; that is welcome.

## Permissions during long runs

A multi-hour `/hunt` triggers many approval prompts in Claude Code's default mode. The Claude Code docs describe how to pre-approve a project's own commands (the lab's Python, `tools/`, `scripts/`, `git add` and `git commit`) and the maths sites the lit-checker reads; that is your call and is not shipped in this repo.

## Repo history note

History was rewritten on 2026-11-30 to remove an accidentally committed GAP install and superseded raw compute outputs (old head `944a7e27`, new head `283cd6f1`; every commit and the final tree are unchanged). Clones made before that date must be re-cloned.

## Citing and license

MIT. If you use a result, cite the original problem source given in that problem's `statement.md`, and link this repository at the commit you used. Please do not announce a result from here as proved without an expert having read the write-up and the verifier reports.
