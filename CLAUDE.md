# kogaion — session rules

This repo is an autonomous mathematics research lab run inside Claude Code.

- On session start read `ORCHESTRATOR.md`, then run `.venv/bin/python scripts/ledger.py status` and read `STATUS.md`, then `RESUME.md` if present. The ledger is the memory.
- Entry points: `/hunt` (autonomous loop) and `/attack <problem>` (one user-supplied problem). Both delegate to `ORCHESTRATOR.md`.
- `scripts/ledger.py journey [slug]` shows a problem's research history in the terminal; with no slug, a one-row-per-problem overview. The website draws the same history as an orrery (problem page) and a sigil (rows); `site/` tests: `npm test` in `site/`.
- Python is `.venv/bin/python`. External tools live under `tools/`; `tools/manifest.json` (from `./setup.sh --check`) says which exist.
- Subagent types: `scout`, `lit-checker`, `solver`, `computer`, `verifier`, `formalizer` in `plugin/agents/` (symlinked from `.claude/agents/`; skills likewise in `plugin/skills/`). The same files ship as the `kogaion` Claude Code plugin. The orchestrator never does the mathematics itself.
- Honesty rules (ORCHESTRATOR §0) are non-negotiable: a status is never higher than its verification evidence. Statement drift and "already known" are the two failure modes to check first.
- Never commit compute artifacts over 5 MB; list them in `.gitignore` and say in `compute/report.md` how to regenerate them.
- `STATUS.md` is generated; edit the ledger, not the file. The README scoreboard is regenerated with `scripts/ledger.py readme`.
- Tests: `.venv/bin/python -m pytest tests -q` (lab, worker, scripts); the shared-ledger API lives in `functions/` (TypeScript, Neon Functions): `npm test` (vitest) and `.venv-api/bin/python -m pytest tests/api -q` (HTTP contract suite; needs node and Postgres binaries).
- No absolute machine paths in prompts, scripts, or docs; the repo root is the directory containing `ORCHESTRATOR.md`.
