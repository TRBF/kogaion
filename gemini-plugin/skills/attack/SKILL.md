---
name: attack
description: Bring one conjecture or open problem (plain statement, URL, or arXiv reference) and run the lab's lit-check, solve, and verify pipeline on it alone. Use when the user says /attack, "try to prove this", or pastes a conjecture.
---

# /attack <statement | URL | arXiv id[, section]>

**Where:** this skill works inside the lab checkout (the directory containing `ORCHESTRATOR.md`). If the current directory is not one, look for `~/kogaion` and `cd` there; if that does not exist either, run `/setup` first and then continue here.

Run the lab on exactly one user-supplied problem. Read `ORCHESTRATOR.md` first; §0 (honesty), §3, §5, §6 and §9 apply verbatim. Use Gemini models only: run the orchestrator session on **Carbon** (`flash` tier), dispatch orchestrator-like subagents (`scout`, `lit-checker`) with `Model: "flash"` (Carbon), and dispatch heavy math subagents (`solver`, `computer`, `verifier`, `formalizer`, and critics) with `Model: "pro"` (Neon). Run `./setup.sh --check` so `tools/manifest.json` is fresh.

1. **Intake.**
   - URL or arXiv id: dispatch a `scout` to fetch it and return the verbatim statement, source citation, and known partial results. Do not paraphrase.
   - Plain text: use it verbatim; source is `user, <today's date>`. Ask the user only if a quantifier or definition is genuinely ambiguous; otherwise record your reading in `statement.md` under "Interpretation".
   - Pick a kebab-case slug (`<author>-<key-terms>`), write the statement to a temp file, and run:
     ```
     .venv/bin/python scripts/new_problem.py <slug> --title "<title>" --source "<source>" --statement-file <tmpfile> --N <1-5> --T <0-1>
     ```
2. **Lit-check (§3).** Dispatch `lit-checker` with `problems/<slug>/statement.md`; save its report as `problems/<slug>/lit_check.md`. If `SOLVED`: upsert status `ALREADY_SOLVED` with the citation, tell the user, stop. If `AMBIGUOUS`: upsert `AMBIGUOUS`, tell the user what is unclear, stop.
3. **Score (§4)** and upsert `OPEN` with the revised `N`, `T`.
4. **Solve (§5)** under the §9 budget: one `computer` plus up to three `solver`s with different strategies, then a fresh critic. Attempts go to `problems/<slug>/attempts/`, code and outputs to `problems/<slug>/compute/` with a `report.md`.
5. **Verify (§6)** anything claimed: 6.1 statement fidelity, 6.2 novelty re-check, 6.3 three adversarial `verifier`s who never saw the solving process, 6.4 `formalizer` if the manifest has `"lean": true`. Reports go to `problems/<slug>/verification.md`.
6. **Record.** Upsert the final status with `result_summary` and `verification_level`. If the status is PARTIAL or higher, write `problems/<slug>/writeup.tex`. Commit. Tell the user the status and exactly what was and was not verified.

Never say "proved" for anything below `SOLVED_FORMAL`; present `SOLVED_INFORMAL` as "needs expert review".
