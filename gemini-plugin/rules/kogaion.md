---
trigger: glob
globs: "**/ORCHESTRATOR.md, **/ledger.jsonl, **/problems/**"
description: kogaion autonomous mathematics research lab session rules for Gemini models in Antigravity.
---

# kogaion — session rules (Gemini / Antigravity)

This repo is an autonomous mathematics research lab run inside Antigravity using Gemini models only.

- On session start read `ORCHESTRATOR.md`, then run `.venv/bin/python scripts/ledger.py status` and read `STATUS.md`, then `RESUME.md` if present. The ledger is the memory.
- Entry points: `/hunt` (autonomous loop) and `/attack <problem>` (one user-supplied problem). Both delegate to `ORCHESTRATOR.md`.
- Python is `.venv/bin/python`. External tools live under `tools/`; `tools/manifest.json` (from `./setup.sh --check`) says which exist.
- Subagent types: `scout`, `lit-checker`, `solver`, `computer`, `verifier`, `formalizer` in `gemini-plugin/agents/` (loaded via the `kogaion` Antigravity plugin). Always use Gemini models only: run the orchestrator and orchestrator-like subagents (`scout`, `lit-checker`) on **Carbon** (`Model: "flash"`), and run solving/verification subagents (`solver`, `computer`, `verifier`, `formalizer`, critics) on **Neon** (`Model: "pro"`). The orchestrator never does the mathematics itself.
- Honesty rules (ORCHESTRATOR §0) are non-negotiable: a status is never higher than its verification evidence. Statement drift and "already known" are the two failure modes to check first.
- Never commit compute artifacts over 5 MB; list them in `.gitignore` and say in `compute/report.md` how to regenerate them.
- `STATUS.md` is generated; edit the ledger, not the file. The README scoreboard is regenerated with `scripts/ledger.py readme`.
- Tests: `.venv/bin/python -m pytest tests -q`.
- No absolute machine paths in prompts, scripts, or docs; the repo root is the directory containing `ORCHESTRATOR.md`.
