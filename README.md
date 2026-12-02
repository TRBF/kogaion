<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="site/public/logo-white.png">
  <img src="site/public/logo-black.png" width="120" alt="kogaion logo">
</picture>

<h1>kogaion</h1>

<p><strong>Prove math conjectures on your own machine.</strong></p>

<p><a href="https://kogaion-lab.com/"><strong>kogaion-lab.com</strong></a></p>

<p>
<a href="https://github.com/TRBF/kogaion/actions/workflows/check.yml"><img src="https://github.com/TRBF/kogaion/actions/workflows/check.yml/badge.svg" alt="Check"></a>
<a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-black.svg" alt="License: MIT"></a>
<a href="#quickstart"><img src="https://img.shields.io/badge/Claude%20Code-plugin-black.svg" alt="Claude Code plugin"></a>
<a href="#quickstart"><img src="https://img.shields.io/badge/Antigravity%20%2F%20Gemini-plugin-black.svg" alt="Antigravity / Gemini plugin"></a>
</p>

</div>

kogaion is an AI research lab you run yourself. It finds open math problems, or takes one you give it, then searches, computes, proves, and tries to break its own proof before it tells you anything. It runs on Claude Code and Google Antigravity (Gemini models) today; Codex and other coding agents are planned. No PhD required.

> **Every result is machine-generated and needs review by a human expert before it is announced, cited, or believed.** The lab's job is to make that review cheap: each result ships with its exact source statement, the full attempt history, reproducible code, independent verifier reports, and, where marked, a kernel-checked Lean proof or a DRAT certificate.

## Contents

- [Quickstart](#quickstart)
- [Results](#results)
- [How it works](#how-it-works)
- [Honesty rules](#honesty-rules)
- [Repository map](#repository-map)
- [Reproducing a result](#reproducing-a-result)
- [Website](#website)
- [Contributing and support](#contributing-and-support)
- [Citing and license](#citing-and-license)

## Quickstart

**1. Install.** Open your coding agent (Claude Code or Antigravity) anywhere and paste one sentence:

```
Install kogaion: fetch https://raw.githubusercontent.com/TRBF/kogaion/main/INSTALL.md and follow it.
```

**2. Open the lab.**

```bash
cd ~/kogaion
claude            # Claude Code, or open ~/kogaion in Antigravity / run `agy`
```

**3. Run it.** Inside the agent, `/hunt` finds and attacks open problems on its own; `/attack "<a conjecture, URL, or arXiv id>"` hands it one.

<details>
<summary>Other ways to install: Claude Code plugin, Antigravity (Gemini) plugin, one shell line, from source</summary>

As a Claude Code plugin, from any directory (afterwards `/kogaion:hunt` and `/kogaion:attack` work from anywhere):

```
/plugin marketplace add TRBF/kogaion
/plugin install kogaion@kogaion
/kogaion:setup
```

As an Antigravity (Gemini-only) plugin, from a local checkout (or open the cloned repo in Antigravity, where `.agents/plugins/kogaion` activates automatically):

```bash
agy plugin install ./gemini-plugin
```

Afterwards `/setup`, `/hunt`, and `/attack` are available in Antigravity using Gemini Carbon (`flash`) for orchestrator-like roles and Gemini Neon (`pro`) for solving and verification.

One shell line:

```bash
curl -fsSL https://raw.githubusercontent.com/TRBF/kogaion/main/install.sh | bash     # Linux / macOS
irm  https://raw.githubusercontent.com/TRBF/kogaion/main/install.ps1 | iex           # Windows PowerShell (sets up WSL2)
```

From source:

```bash
git clone https://github.com/TRBF/kogaion && cd kogaion
./setup.sh            # core: Python venv + cadical, kissat, drat-trim, nauty  (~5 min)
./setup.sh --check    # see which tiers are present (writes tools/manifest.json)
```

Optional, large and slow: `./setup.sh --lean` (Lean 4 + Mathlib, ~8 GB, for machine-checked proofs) and `./setup.sh --gap` (GAP, ~1.7 GB, for group theory). Without a C compiler the compiled solvers are skipped and the Python tier still works. Requirements: Linux (macOS best-effort, Windows via Git Bash or WSL2), Python 3.12 or newer, gcc, make, git, curl. Full details, platform notes, cost and permission tips: [INSTALL.md](INSTALL.md) and [docs/RUNNING.md](docs/RUNNING.md).

</details>

## Results

Each row below is one verified result, generated from the ledger; the wording is the ledger's, and the counts per status are at the top of [STATUS.md](STATUS.md).

<!-- scoreboard:start -->
| status | problem | result | verification |
|---|---|---|---|
| SOLVED_FORMAL | [`ctln-proper-sources-die`](problems/ctln-proper-sources-die/) | Every proper source of a CTLN dies: x_j(t) -> 0 for a source node j with an outgoing edge (CTLN.proper_source_dies_legal); independent third proof, see novelty review | independent verifiers |
| SOLVED_FORMAL | [`kamatchi-arumugam-distance-antimagic`](problems/kamatchi-arumugam-distance-antimagic/) | DISPROVED (the general conjecture, exactly as stated): the Kamatchi-Arumugam conjecture that every twin-free graph is distance antimagic (JCMCC 84 (2013) Conj 3.1; AimPL 1.45) is FALSE | Lean 4, 0 sorry |
| PARTIAL | [`barat-non-nested-matching-ordered-ramsey`](problems/barat-non-nested-matching-ordered-ramsey/) | Barat-Gyarfas-Toth Conjecture 2.5 (R(n) = 3n-1 for monochromatic non-nested n-matchings in 2-coloured ordered K_m) verified for n = 4, 5, 6, 7: R(4)=11, R(5)=14, R(6)=17, R(7)=20, each with an explicit lower-bound colour | DRAT certificates + independent verifiers |
| PARTIAL | [`behague-hypercube-connected-1-factorization-r-d`](problems/behague-hypercube-connected-1-factorization-r-d/) | r(d) = 3 for every 3 <= d <= 54 (previously known only for d = 3, 4, 6): there is a 1-factorization of Q_d in which every 3 perfect matchings have connected union | independent verifiers |
| PARTIAL | [`binary-determinant-spectrum`](problems/binary-determinant-spectrum/) | Order-11 case settled (computer-assisted, maintainer verified, needs expert review): the \|det\| spectrum of 11x11 (0,1)-matrices (= normalized spectrum of 12x12 +-1 matrices) is exactly the Orrick-Solomon conjectured se | maintainer: proof review CORRECT WITH GAPS (minor wording on |
| PARTIAL | [`hahn-rainbow-connection-dirac-rc2`](problems/hahn-rainbow-connection-dirac-rc2/) | Caro-Lev-Roditty-Tuza-Yuster Problem 4.3 / Hahn: every non-complete graph with delta >= ceil(n/2) has rc = 2 for all n <= 12 (exhaustive; n <= 11 independently re-verified by a second exact solver; n = 12 (495,369,039 gr | DRAT certificates + independent verifiers |
| PARTIAL | [`intersecting-triangulations-ekr`](problems/intersecting-triangulations-ekr/) | Kalai-Meagher conjecture holds for N = 10: every intersecting family of triangulations of a convex 10-gon has at most C_7 = 429 members, and the only maximum families are the 10 ear-stars (Ellis uniqueness version) | DRAT certificates + independent verifiers |
| PARTIAL | [`kardos-strong-6-edge-colouring-truncated-cubic`](problems/kardos-strong-6-edge-colouring-truncated-cubic/) | Kardos question (chi_s(T(G)) = 6 for every simple cubic G): verified for all 7,875,918 connected simple cubic G with n <= 22 and all bridged G with n <= 24 (previously: bases <= 4 vertices) | independent verifiers |
| PARTIAL | [`kourovka-20-37-hooshmand-subset-factorization`](problems/kourovka-20-37-hooshmand-subset-factorization/) | PARTIAL: Kourovka 20.37 holds for every finite group all of whose nonabelian composition factors have order < 29120, i.e | independent verifiers |
| PARTIAL | [`kourovka-21-130-sun-distinct-cyclic-sums`](problems/kourovka-21-130-sun-distinct-cyclic-sums/) | Sun conjecture (Kourovka 21.130) proved in new cases: (R1) all \|A\| <= 9 in every finite abelian group of odd order (exhaustive universal relation-pattern certificate up to S_n symmetry: 5,096 orbits at n=8, 212,775 at  | independent verifiers |
| PARTIAL | [`lattice-sensitivity-zd-colorings`](problems/lattice-sensitivity-zd-colorings/) | Boppana arXiv:1207.1824 Conjecture 1 (Aaronson): every nontrivial 2-colouring of Z^d has a point of sensitivity at least (d/3)^(1/4); Lean statement LatticeSensitivity.lattice_sensitivity_lower_bound | shared ledger: Lean kernel build pass (leanprover/lean4:v4.3 |
| PARTIAL | [`meunier-stable-kneser-chromatic-number`](problems/meunier-stable-kneser-chromatic-number/) | (A) THEOREM (verified 3/3, conditional on Talbot 2003 Thm 3 uniqueness): for all s >= 3, k >= 2 with 2s > k^2-k-4, chi(KG_s(sk+2,k)) = s+2, i.e | DRAT certificates + independent verifiers |
| PARTIAL | [`rectangle-free-grid-5-coloring`](problems/rectangle-free-grid-5-coloring/) | Explicit rectangle-free 5-colourings of the 11x36, 11x37, 11x38 and 12x36 grids, kernel-checked (decide); 5-colourability only, not the full OBS_5 question | shared ledger: Lean kernel build pass (leanprover/lean4:v4.3 |
<!-- scoreboard:end -->

`SOLVED_FORMAL` means the full statement is proved and kernel-checked in Lean 4 with Mathlib. `PARTIAL` means a verified result weaker than the full statement: a finite range, a special case, or a bound. The ledger entry for the `SOLVED_FORMAL` result ends: "STILL recommend human expert review of novelty before announcement." The full ledger, including the active queue, stalled problems and rejected attempts, is in [STATUS.md](STATUS.md); each problem folder under [`problems/`](problems/) holds the statement, attempts, code, and verifier reports. Regenerate this table with `.venv/bin/python scripts/ledger.py readme`.

## How it works

```
1. find      scout reads curated problem lists and records statements verbatim
2. check     lit-checker confirms the problem is still open (default: suspicion)
3. attack    computer + up to three solvers try in parallel; a critic judges
4. break     statement fidelity, novelty re-check, three adversarial verifiers
5. certify   formalizer: Lean 4 proof, DRAT certificate, or independent reimplementation
```

Only after step 5 does a status change land in the ledger. The orchestrator (your coding-agent session) plans, dispatches, and keeps the ledger; it never does the mathematics itself. The six agent roles are Markdown prompts in [`plugin/agents/`](plugin/agents/).

- Human explanation of every stage, status label and verification level: [docs/METHODOLOGY.md](docs/METHODOLOGY.md)
- The exact operating prompt the orchestrator follows: [ORCHESTRATOR.md](ORCHESTRATOR.md)
- Cost and budget policy: [docs/RUNNING.md](docs/RUNNING.md#what-it-costs) and ORCHESTRATOR.md section 9

<details>
<summary>The six agent roles</summary>

- **scout** finds candidate problems in curated sources and records statements verbatim.
- **lit-checker** decides whether a problem is still open, logging every query. Defaults to suspicion.
- **solver** attacks with one assigned strategy, every step written out, gaps marked.
- **computer** does the experiments: small cases, SAT, CP-SAT, counterexample search, exact arithmetic, saved reproducible code.
- **verifier** is told the proof is wrong and hunts for the error. Three of them, independently, before anything counts.
- **formalizer** writes the Lean 4 proof or checks the certificate.

</details>

## Honesty rules

These are the first lines of [ORCHESTRATOR.md](ORCHESTRATOR.md) and override everything else.

1. **A false "solved" is the worst possible outcome.** It is far worse than solving nothing. LLM-generated proofs of open problems are wrong by default. Treat every claimed proof as wrong until it survives verification.
2. **Statement drift is the #1 failure mode.** Before marking anything solved, confirm that the exact statement proved is the original open problem, not a special case, a weaker variant, a misread quantifier, a different normalization, or a "for sufficiently large n" version of an "all n" claim. If it is a special case, label it PARTIAL.
3. **"Already known" is the #2 failure mode.** Many "open" problems in lists were solved years ago and the list was never updated. Check thoroughly before and after solving.
4. Never phrase a result more strongly than its verification status supports. Never delete or downgrade evidence of a failure to make the ledger look better.
5. If you are unsure, the status is `UNVERIFIED`, not `SOLVED`.

## Repository map

| path | what it is |
|---|---|
| [`ORCHESTRATOR.md`](ORCHESTRATOR.md) | the operating prompt: discovery, lit-check, scoring, solving, verification, budget |
| [`plugin/agents/`](plugin/agents/) | the six agent prompts for Claude Code (symlinked into `.claude/agents/`) |
| [`plugin/skills/`](plugin/skills/) | `setup`, `hunt`, `attack`: the Claude Code entry points (symlinked into `.claude/skills/`); `plugin/` is also the Claude Code plugin |
| [`gemini-plugin/`](gemini-plugin/) | Antigravity plugin (Gemini models only): `plugin.json`, six subagents (Carbon/`flash` for orchestrator-like roles, Neon/`pro` for solving/verification), `setup`/`hunt`/`attack` skills, and scoped rules (symlinked into `.agents/plugins/kogaion`) |
| [`CLAUDE.md`](CLAUDE.md) | rules every Claude Code session in this repo follows |
| [`GEMINI.md`](GEMINI.md) | rules every Antigravity / Gemini session in this repo follows |
| [`scripts/ledger.py`](scripts/ledger.py) | ledger upsert, `STATUS.md` and README scoreboard generation |
| [`scripts/new_problem.py`](scripts/new_problem.py) | scaffold a user-supplied problem (used by `/attack`) |
| [`scripts/doctor.py`](scripts/doctor.py) | tool probe; writes `tools/manifest.json` |
| [`scripts/lint_ledger.py`](scripts/lint_ledger.py) | refuses any ledger status the problem files do not support (runs in CI) |
| [`setup.sh`](setup.sh), [`install.sh`](install.sh), [`install.ps1`](install.ps1) | tiered installer and the one-line wrappers |
| [`problems/<slug>/`](problems/) | per-problem statement, lit-check, attempts, compute, verification, Lean, write-up |
| [`ledger.jsonl`](ledger.jsonl) | append-only record of every status change |
| [`STATUS.md`](STATUS.md) | generated summary: counts, results, queue, failures |
| [`discovery/`](discovery/) | raw scout output |
| [`lean/OpenProblems/`](lean/OpenProblems/) | Lean 4 project (Mathlib) holding the formal proofs |
| `tools/` | cadical, kissat, drat-trim, nauty, GAP (untracked installs) |
| [`docs/`](docs/) | [methodology](docs/METHODOLOGY.md), [running the lab](docs/RUNNING.md), design specs, plans |
| [`site/`](site/) | presentation website (Next.js static export), built from `site/data/ledger.json` |
| [`.github/`](.github/) | CI ([check.yml](.github/workflows/check.yml)), Pages deploy, issue and PR templates |
| [`api/`](api/) | the shared ledger service (FastAPI + Postgres): registration, claims, submissions, review gates |
| [`worker/`](worker/) | the build gate: rebuilds every submitted Lean proof in a rootless podman sandbox |
| [`deploy/`](deploy/) | idempotent scripts for the reference instance on Azure, and `docker-compose.yml` for self-hosting ([docs/SELF-HOSTING.md](docs/SELF-HOSTING.md)) |

## Reproducing a result

1. Run `./setup.sh` (add `--lean` for the Lean proofs, `--gap` for group-theory computations).
2. Open `problems/<slug>/compute/report.md`; it records exactly what was computed and the command to rerun it. Outputs over 5 MB are not committed and the report says how to regenerate them.
3. Read `problems/<slug>/verification.md` for the verifier reports, and run `lake build` in [`lean/OpenProblems`](lean/OpenProblems/) to re-check every Lean proof.

## Website

Live at **https://kogaion-lab.com/**: the scoreboard, the pipeline, and the install and run instructions, always in sync with the ledger. It also shows the shared board: what other labs are working on, what they submitted, and what passed the three gates; refreshed every 15 minutes. Building it locally or on a fork: [docs/RUNNING.md](docs/RUNNING.md#website).

## Contributing and support

- **Your lab proved something?** Fork, keep the whole problem folder (statement, attempts, compute report, verifier reports, write-up, Lean or certificates), and open a pull request with one problem per PR. CI runs the tests and `scripts/lint_ledger.py`, which refuses any status the files do not support; a maintainer reads the verification reports before merge. Unsure? Submit it as `UNVERIFIED`; that is welcome. Details: [CONTRIBUTING.md](CONTRIBUTING.md) and the [PR checklist](.github/PULL_REQUEST_TEMPLATE.md).
- **Several labs?** Opt in to the shared ledger (`scripts/ledger.py register`) to see who is working on what and to send Lean results through automated rebuild and review: [docs/RUNNING.md](docs/RUNNING.md#shared-ledger-optional). Your local ledger stays the source of truth.
- **Not ready for a PR?** Open a [result issue](.github/ISSUE_TEMPLATE/result.md) with a link to your fork.
- **Something broke?** Open a [bug issue](.github/ISSUE_TEMPLATE/bug.md) with what you ran, your OS, and the doctor table from `./setup.sh --check`.
- **Running it for hours?** Approval prompts, cost, and the repo history note are in [docs/RUNNING.md](docs/RUNNING.md).

## Citing and license

[MIT](LICENSE). If you use a result, cite the original problem source given in that problem's `statement.md`, and link this repository at the commit you used. Please do not announce a result from here as proved without an expert having read the write-up and the verifier reports.
