# Novelty review (gate 3) for submission 634dec1b-f094-4a0b-81e8-7ea705af82d5

Verdict: **new** (2026-12-01T21:03:43.882941+00:00).
Citation: Fenner-Gasarch-Glover-Purewal, Rectangle Free Coloring of Grids (arXiv:1005.3750) Open Question 5; the 11x36, 11x37, 11x38 and 12x36 cells were open (not in FGGP, Zelenskiy et al. 2026, Steinbach-Posthoff, Gasarch sources)

# DRAFT novelty review: rectangle-free-grid-5-coloring

**DRAFT for the maintainer. Nothing here has been posted; the verdict is the maintainer's decision.**

Submission `634dec1b-f094-4a0b-81e8-7ea705af82d5` · claimed `PARTIAL` · build `pass` · toolchain `leanprover/lean4:v4.37.0-rc1 / mathlib 31ce06eaadf4a200c0e1407c5f10953cf606b8f8`
Axioms reported by the worker: `Classical.choice, Quot.sound, propext` · payload sha256 `2cb9f9ec94fa16d38f074a677bfec9dd5ce7c560d7940458bc693458ef2bedfc` · theorems `RectangleFreeGrid5.exists_rectangleFree_11x36, RectangleFreeGrid5.exists_rectangleFree_11x37, RectangleFreeGrid5.exists_rectangleFree_11x38, RectangleFreeGrid5.exists_rectangleFree_12x36`

## Ledger novelty notes (verbatim)

- lit_verdict: OPEN (med). OBS_5 undetermined. 2026 Zelenskiy et al. settle 6-10 rows. 20 open cells: 11x36-39, 12x36, 16x31-33, 17x31-32, 18-20x31, 26x26-29, 27x27-29. Squares: 26 <= b5(2) <= 28
- result_summary: Four previously open grid sizes (11x36, 11x37, 11x38, 12x36) admit rectangle-free 5-colourings (explicit certificates); hence the max 5-colourable width for 12 rows is exactly 36, and G_{12,37}, G_{13,36} (and transposes) are new members of OBS_5. Remaining open cells: 11x39, 16-20x31, 16x32-33, 17x32, 26x26-29, 27x27-29.
- verification_level: FORMAL (certificates): Lean 4 + Mathlib kernel-checked colourability of 11x36, 11x37, 11x38, 12x36 (decide +kernel, 0 sorry, axioms propext/Classical.choice/Quot.sound); Lean statement fidelity confirmed FAITHFUL by separate verifier; 6.1 fidelity CORRECT; 6.2 novelty NEW (med-high); 6.3 three independent checkers; OBS_5 corollaries rest on exact counting (verified, not formalized)

## Suggested verdict (DRAFT): `new`

The ledger's lit-check (OPEN, medium) lists 20 open cells for 5 colours, including 11x36-39 and 12x36; the novelty check of 2026-11-27 found no 11- or 12-row 5-colourings of these widths in Fenner-Gasarch-Glover-Purewal, Zelenskiy et al. (2026; their block construction provably caps at width 35 for 11-12 rows), Steinbach-Posthoff (4 colours only) or Gasarch's later writings. verification_level records novelty NEW (med-high). Suggested: new.

Suggested citation: Fenner-Gasarch-Glover-Purewal, Rectangle Free Coloring of Grids (arXiv:1005.3750) Open Question 5; the 11x36, 11x37, 11x38 and 12x36 cells were open (not in FGGP, Zelenskiy et al. 2026, Steinbach-Posthoff, Gasarch sources)

## Command the maintainer would run (not run by the drafting agent)

```bash
.venv/bin/python scripts/ledger.py review 634dec1b-f094-4a0b-81e8-7ea705af82d5 --novelty new --citation "Fenner-Gasarch-Glover-Purewal, Rectangle Free Coloring of Grids (arXiv:1005.3750) Open Question 5; the 11x36, 11x37, 11x38 and 12x36 cells were open (not in FGGP, Zelenskiy et al. 2026, Steinbach-Posthoff, Gasarch sources)" --report /home/trbf/.claude/jobs/af042333/tmp/reviews/rectangle-free-grid-5-coloring/novelty.md
```

