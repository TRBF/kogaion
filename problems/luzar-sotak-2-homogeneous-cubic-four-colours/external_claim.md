# External claim: Lean 4 proof of Problems 5.1 and 5.2 (issue #18)

- Claim: https://github.com/purritolover/two-homogenous-cubic (Lean 4.34.1, Mathlib v4.34.1; DOI 10.5281/zenodo.25667468), reported in https://github.com/TRBF/kogaion/issues/18 on 2026-12-26.
- By its own account the proof was written by an AI, no mathematician has checked it, and nobody outside that project has repeated the build.
- Status here: **not verified**. The ledger status is unchanged.

## Checked here on 2026-12-27, without compiling anything

| Check | Result |
|---|---|
| `p51-sources.tar.xz` sha256 | matches the published `963a863a…70788` |
| Source files against the archive's `src.sha` | 8,870 of 8,870 match |
| `P51/Final.lean` in the archive against the copy in the repository | identical |
| Text search for `sorry`, `admit`, `axiom`, `native_decide`, `implemented_by`, `extern`, `unsafe`, `skipKernelTC`, `run_cmd`, `addDecl`, `IO.` | no hits |
| Imports of `P51.Final` | all present in the archive; the only outside import is Mathlib |
| `homogeneous_colouring_four` against Problem 5.1 | same statement: every finite cubic graph with a 2-homogeneous colouring (in any number of colours) has one with values in `Fin 4` |
| `IsHomogeneousColoring` | proper, and exactly `k` colours on the open neighbourhood of every vertex, as in the source; same text as `Arxiv.«2511.02892».IsHomogeneousColoring` in formal-conjectures |
| `homogeneous_colouring_bridgeless` against Problem 5.2 | states a bound on the order of connected bridgeless cubic graphs without a 2-homogeneous colouring, which is equivalent to "finitely many" |

This was a reading by the orchestrating session, not a §6.1 verifier report.

## Not checked

- The build and the `#print axioms` output. The project's README asks for about 60 GB of disk, 16 GB of memory and at least 140 processor hours; the lab machine has 7 GB of memory.
- Novelty (§6.2) and the informal argument (`paper-argument.md`).

## To settle it

Run `verify.sh p51-sources.tar.xz build` on a machine of that size, in a sandbox without network or credentials (Lean elaboration runs the author's code), then `lean4checker`; then a `verifier-fidelity` dispatch and a NOVELTY lit-check.
