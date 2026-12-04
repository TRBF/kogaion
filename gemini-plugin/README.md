# kogaion (Gemini / Antigravity Plugin)

**Prove math conjectures on your own machine.**

This is the Antigravity plugin for [kogaion](https://kogaion-lab.com/), configured exclusively for Gemini models: **Carbon** (`flash` tier) for the orchestrator and orchestrator-like roles (`scout`, `lit-checker`), and **Neon** (`pro` tier) for deep mathematical solving and verification (`solver`, `computer`, `verifier`, `formalizer`). It mirrors the prompts, instructions, skills, and six subagent roles of the Claude Code plugin in `plugin/`, without conflicting with it.

## Included components

- **Skills**
  - `/setup` — Install or update the kogaion lab on this machine by following `INSTALL.md`.
  - `/hunt` — Run the autonomous open-problems research loop (`ORCHESTRATOR.md`).
  - `/attack` — Bring one conjecture, URL, or arXiv id through lit-check, solve, and adversarial verification.
- **Subagents** (Gemini models only)
  - `scout` *(Carbon / `flash`)* — Finds genuine open problems from curated sources and records verbatim statements.
  - `lit-checker` *(Carbon / `flash`)* — Determines whether a problem is still open with a logged literature search.
  - `solver` *(Neon / `pro`)* — Attacks a problem with one assigned strategy, marking gaps honestly.
  - `computer` *(Neon / `pro`)* — Runs reproducible computational experiments, counterexample searches, SAT/ILP, and exact arithmetic.
  - `verifier` *(Neon / `pro`)* — Adversarial proof checker and statement-fidelity auditor.
  - `formalizer` *(Neon / `pro`)* — Formalizes statements and proofs in Lean 4 + Mathlib with 0 `sorry`.
- **Rules**
  - `rules/kogaion.md` — Session rules scoped to kogaion lab files (`ORCHESTRATOR.md`, `ledger.jsonl`, `problems/**`).

## Installing in Antigravity

From a local checkout of this repository:

```bash
agy plugin install ./gemini-plugin
```

Or copy/symlink `gemini-plugin/` into `~/.gemini/config/plugins/kogaion`.

When working directly inside the cloned `kogaion` repository, the workspace symlink at `.agents/plugins/kogaion` activates the plugin automatically.

## Prerequisites

Run `/setup` (or `./setup.sh` inside the repo) to install the Python virtual environment and optional compiled solvers (`cadical`, `kissat`, `drat-trim`, `nauty`), plus optional `--lean` (Lean 4 + Mathlib) and `--gap` tiers.
