# Contributing

The public ledger only contains results that CI and a maintainer have looked at. That is the whole point of the project, so the bar is files, not claims.

## If your lab proved something

1. **Fork first.** `/hunt` and `/attack` commit to your clone's `main`. Fork `TRBF/kogaion`, point your clone's `origin` at the fork, and push there.
2. **Open a pull request** that adds or updates exactly one `problems/<slug>/` folder and the ledger lines for it. One problem per PR.
3. **The folder must contain** (see `docs/METHODOLOGY.md`, "Problem directory contract"):
   - `statement.md` with the verbatim statement and source citation
   - `lit_check.md` written by a `lit-checker` agent (not a scout or the orchestrator), with non-empty QUERIES RUN and CHANNELS sections, and for PARTIAL or above a `novelty_check.md` whose NOVELTY CLASS matches the ledger's `novelty_class`
   - `attempts/` (every attempt, including the failed ones)
   - `compute/` with code, outputs under 5 MB, and `compute/report.md` saying how to regenerate the rest
   - at least one `verification*.md` with the independent verifier reports
   - `writeup.tex` for anything PARTIAL or above
   - `lean/` with the Lean sources, if the status is SOLVED_FORMAL by Lean; or the certificate files (DRAT etc.) and the checker command
4. **The ledger lines** go at the end of `ledger.jsonl` (append-only; never edit old lines). The final record must carry `result_summary` and `verification_level`, and for PARTIAL or above `novelty_class` (`new | independent_reproof | known`; an `independent_reproof` also carries `novelty_prior` and a `result_summary` beginning "Independent reproof of a result first posted at <URL> on <date>:", per ORCHESTRATOR.md §6.2).
5. **Status can never exceed evidence.** `scripts/lint_ledger.py` enforces the file requirements; a maintainer reads the verification reports. If in doubt, submit as `UNVERIFIED` and say so in the PR; that is a normal, welcome contribution.
6. **Bot pull requests.** A PR labelled `bot` on a `bot/<slug>-<id>` branch was opened by the archive bot after a shared-ledger submission passed the build, fidelity and novelty gates; it auto-merges after a one-hour veto window once CI is green (`ARCHIVE_VETO_HOURS` in `scripts/archive_merge.py`). A maintainer stops it by adding the label `veto` or closing the PR.

CI runs the tests and the ledger lint on every PR. Lean proofs are rebuilt by a maintainer before merge (Mathlib is too large for CI).

If you use the shared ledger, `scripts/ledger.py submit <slug>` sends a Lean result for automated verification; the maintainer still reads the reports. Manual PRs remain welcome.

## Other contributions

Fixes to the orchestrator prompt, agents, installer, scripts, or site are welcome as ordinary PRs. Keep `ORCHESTRATOR.md` §0 intact: those rules are not up for negotiation.

## Not accepted

Results without their attempt history, statements paraphrased from the source, compute artifacts over 5 MB, or any change that raises a status without new evidence.
