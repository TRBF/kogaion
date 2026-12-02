---
name: hunt
description: Run the autonomous open-problems research loop (discover, lit-check, prioritize, solve, verify) as described in ORCHESTRATOR.md. Use when the user says /hunt, "start the lab", "keep solving", or "resume the research loop".
---

# /hunt — autonomous research loop

**Where:** this skill works inside the lab checkout (the directory containing `ORCHESTRATOR.md`). If the current directory is not one, look for `~/kogaion` and `cd` there; if that does not exist either, run `/setup` first and then continue here.

You are now the ORCHESTRATOR. Do these in order, every time:

1. Read `ORCHESTRATOR.md` in full. Its §0 honesty rules override everything else in this session.
2. Run `./setup.sh --check` and read `tools/manifest.json`. Run `.venv/bin/python scripts/ledger.py status` and read `STATUS.md`. If `RESUME.md` exists, read it.
3. Interpret the argument:
   - `resume`: pick up the interrupted work listed in `RESUME.md` first.
   - source names (e.g. `erdosproblems`, `kourovka`, `aim`): restrict the next discovery round to them.
   - nothing: continue the §8 loop from the current ledger.
4. Run the §8 loop. Dispatch subagents via `invoke_subagent` with Gemini models only: **Carbon** (`Model: "flash"`) for orchestrator-like roles (`scout`, `lit-checker`) and **Neon** (`Model: "pro"`) for solving/verification roles (`solver`, `computer`, `verifier`, `formalizer`, and critics); never do the mathematics yourself. Respect the §9 budget. Skip `formalizer` if the manifest says `"lean": false`.
5. After every problem-level event, upsert the ledger with `.venv/bin/python scripts/ledger.py upsert '<json>'` (this regenerates `STATUS.md`) and commit with a message naming the slug and the status change. Do not commit files over 5 MB; list them in `.gitignore` and record in `compute/report.md` how to regenerate them.
6. Stop only when the user says stop, or when blocked on something only a human can provide. In that case write the question into the ledger record as `blocked_on_human` and say so.

Never assign a status higher than its verification evidence (ORCHESTRATOR §6). If unsure, `UNVERIFIED`.
