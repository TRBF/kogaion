# kogaion_check

The worker's trust root for statements and axioms. It is a small Lean program, compiled once on the worker VM
with the lab's pinned toolchain, that reads a built submission's environment and prints one line per fact. The
worker's verdict (`worker/verdict.py`) is parsed only from these lines.

## Why a precompiled program

The old last step elaborated a worker-written `Check<tag>.lean` (`#check @T`, `#print axioms T`) inside an
environment that imports the submission. A submission can redefine those commands or install notation,
unexpanders and delaborators, so the printed statement or axiom list could be forged or misleading. This program
is compiled from this directory only, and it imports the submission with `loadExts := false`: no initializer,
environment extension, attribute handler, delaborator or unexpander of any imported module runs. It reads the
constant map and nothing else.

## What it prints

`kogaion_check <module> <name>...` prints, for each name:

| record | payload |
| --- | --- |
| `KOGAION_KIND <name> :: <kind>` | `theorem`, `definition`, `axiom`, `opaque`, `quot`, `inductive`, `constructor` or `recursor`, plus ` unsafe` or ` partial` when that applies |
| `KOGAION_TYPE <name> :: <type>` | the type, pretty printed with default options (readable form; may be cut) |
| `KOGAION_TYPE_RAW <name> :: <type>` | the type with `pp.all true`, `pp.notation false`, `pp.unicode.fun false` (reference form; never cut) |
| `KOGAION_TYPE_HASH <name> :: <hex>` | `Expr.hash` of the type, lowercase hex: a 32-bit non-cryptographic hint, not a fingerprint |
| `KOGAION_AXIOMS <name> :: a, b, c` | the sorted axioms the constant depends on (`collectAxioms`), nothing after `::` when there are none |
| `KOGAION_CONSTS <name> :: c1@M1, c2@M2` | every constant in the type with the module that declares it (`getModuleIdxFor?`); nothing after `::` when there are none |

or `KOGAION_MISSING <name>` when the constant does not exist, or `KOGAION_BADNAME <raw>` when the argument is not a
plain dotted name. After all names, once per constant:

| record | payload |
| --- | --- |
| `KOGAION_LOCAL_DEF <c> :: <kind> : <type> := <value>` | a constant declared in a module under `OpenProblems.Sub.` (the submission's own), with type and value in `pp.all`; the value is `-` for any non-definition constant (theorem, axiom, opaque, inductive, constructor, recursor, quot) |

`LOCAL_DEF` covers every submission-local constant in any statement, plus one level deeper: the local constants
used by those declarations' types and values and an inductive's constructors. More than 50 is an error
(`KOGAION_ERROR too many local definitions`). Names print with Lean's `«»` escaping. Any exception prints
`KOGAION_ERROR <message>` and exits 3. Exit codes: 0 all found, 1 some name missing or malformed, 2 bad usage,
3 error.

Every record is exactly one line (line breaks and the indentation after them become one space). Only the readable
`TYPE` and `LOCAL_DEF` lines may be cut at 20,000 characters (they then end in ` …`); `TYPE_RAW`, the hash, the
axioms and `CONSTS` are never cut.

## What the verdict does with the records

`worker/verdict.py` (record names in `RECORDS`/`SIGNALS`; a test checks this file uses exactly those):
- `fail:checker` when a `TYPE_RAW` line ends in the cut marker, when `TYPE` or `TYPE_RAW` is Lean's pretty-print
  failure placeholder, when a `CONSTS` module is outside `Init`, `Lean`, `Std`, `Mathlib`, `Batteries`, `Aesop`,
  `Plausible`, `ProofWidgets`, `Qq`, `LeanSearchClient`, `ImportGraph`, `Cli` and `OpenProblems.Sub.<tag>.*` (this job's tag only),
  or when a submission-local constant in `CONSTS` has no `LOCAL_DEF`;
- `fail:payload` when a submission-local constant's name is not a plain ASCII dotted identifier (homoglyph
  defence: `Nat.Prіme` with a Cyrillic `і`). Library constants may have any name; their module proves where they
  come from.
- the checked statement shows, per name, the readable form, `raw:`, `raw_sha256:` (computed by the worker from the
  raw line), `expr_hash32: <hex> (hint only)` and `consts:`, then one `local <kind> <c> : <type> := <value>` line per
  `LOCAL_DEF`.
- the worker (`worker/pipeline.py`) caps the `checked_statement` it sends to the API at 65,536 characters; a longer
  statement is cut there and ends in a visible `[... truncated by the worker at 65536 characters; see log ...]`
  marker. This truncation is cosmetic only: `raw_sha256` is always computed from the complete, uncut `TYPE_RAW` line
  before the cap is applied, so it still covers the full raw statement even when the displayed copy is cut.

Because extensions are not loaded, the readable form uses Lean's builtin delaborators only: notation declared in
Lean's own `Init` or in Mathlib (for example `+` or `∑`) may print as the underlying function application. The
reviewer compares the raw form (not the hash, not the readable form) with the source, and checks each `local`
definition: a statement `T : Erdos.Statement` where the submission defines `Erdos.Statement := True` reads
plausibly by name only.

## Residual risk: crafted `.olean` files

A submission runs code at build time (elaboration), and that code can overwrite another module's `.olean` after the
module was compiled. Lean's `.olean` loader does not validate the file's structure, so lean4checker and this program
could be handed a crafted file rather than what the compiler wrote. Mitigations today: `run.sh` kills every
process (`kill -9 -1`) before copying the `.olean` files, and the check runs in a fresh directory holding only those
copies. A possible hardening is a per-module sequential compile with a hash taken right after each module builds. The
24 h veto window on archive PRs and gate 2 (the human fidelity review) remain behind it.

## What counts as a pass

The verdict accepts a name only when its kind is exactly `theorem` (no `unsafe`, no `partial`). Definitions,
axioms, opaques and the rest are `fail:axioms`. The axiom rule: everything must be in `{propext, Classical.choice,
Quot.sound}`, for every submission.

Version 1 accepts kernel-checked proofs only (spec amendment 2026-12-01, v1 scope). `native_decide` proofs are not
accepted, with or without `bounded_computation`:

- On Lean v4.37 `native_decide` no longer reports `Lean.ofReduceBool`. It adds one axiom per use,
  `<thm>._native.native_decide.ax_<n> : decide P = true` (`Lean/Meta/Native.lean`, `nativeEqTrue`), and
  `KOGAION_AXIOMS` lists those names. A submission could declare an axiom with the same name itself, so allowing
  them by name would be unsafe.
- A manifest with `bounded_computation: true` is rejected in the manifest check, before the sandbox
  (`fail:axioms`); any other axiom, including `Lean.ofReduceBool` and the generated `ax_<n>` names, is `fail:axioms`
  after the check step. The detail says that native_decide / bounded computation proofs are not accepted in
  version 1.
- Future work: a worker-owned check of the generated axiom statements, i.e. re-evaluating each `ax_<n>`'s claim the
  way `nativeEqTrue` does, before such proofs can pass. This conflicts with `importModules (loadExts := false)` and
  needs its own design, plus time and memory limits that fit large native closures (the hypercube closure needed
  about 28 minutes to build and about 29 GB for lean4checker).

## Build (on the worker VM)

Lean core only, no other packages. From this directory, with the toolchain in `lean-toolchain` (a byte-identical
copy of `lean/OpenProblems/lean-toolchain`):

    lake build kogaion_check
    install -m 0755 .lake/build/bin/kogaion_check "$KOGAION_DEPS_DIR/kogaion_check"

`run.sh` calls it as `lake env /deps/kogaion_check OpenProblems.Sub.<tag> "<name>"...` (each name double-quoted) from a fresh project
directory holding only the worker's pins, the read-only packages and the submission's module `.olean` files, after
lean4checker has re-checked those same files. Rebuild it whenever the pinned toolchain changes.

## Checks for the first VM build

The program was written without a Lean toolchain at hand. On the first build, confirm:

1. It compiles with the pinned toolchain; fix any moved API name (the header of `KogaionCheck.lean` lists them,
   including `getUsedConstants`, `getModuleIdxFor?` and `ModuleIdx.toNat`).
2. `importModules (loadExts := false)` loads a Mathlib-importing module, and `PrettyPrinter.ppExpr` works in that
   environment for both option sets (no panic, no "unknown ... extension" error).
3. `loadExts := false` really skips `finalizePersistentExtensions`: build a fixture whose module declares an
   `app_unexpander` (or delaborator) for a constant used in a theorem's type, and confirm the readable form does not
   use it. (Pre-reject also blocks these forms, so build the fixture outside the worker.)
4. KIND values on fixtures: a theorem prints `theorem`, a `def` `definition`, an `axiom` `axiom`, an `unsafe def`
   `definition unsafe`; a `partial def` may compile to an `opaque` plus an implementation, so it may print as
   `opaque` (or `opaque partial`) rather than `definition partial`; record what it prints. A missing name prints the
   missing record and exit 1.
5. `KOGAION_AXIOMS` equals `#print axioms` for the same constant, including `sorryAx` and what `native_decide`
   reports. (Done on v4.37.0-rc1: equal; `native_decide` reports `<thm>._native.native_decide.ax_<n>`, neither
   `Lean.ofReduceBool` nor `Lean.trustCompiler`; version 1 rejects all of them, see "What counts as a pass".)
6. `KOGAION_CONSTS` on a fixture: Mathlib constants print `@Mathlib.<module>`, core ones `@Init...`, the
   submission's own `@OpenProblems.Sub.<tag>.<M>`; a submission `def` used in a statement produces a `LOCAL_DEF` with
   its unfolded value; a homoglyph name (`Nat.Prіme`) ends `fail:payload`; 51 local definitions print the error.
7. `OLEAN_DIR = .lake/build/lib/lean` in `worker/jobdir.py` is where Lake writes the root package's `.olean` files
   for this toolchain (if a module needs more files than its `.olean` to import, extend `_carry_olean`), and
   `lake env` works in the fresh `/work/check` project.
8. lean4checker accepts several module names on one command line (`lake env /deps/lean4checker
   OpenProblems.Sub.<tag> OpenProblems.Sub.<tag>.<M>...`) and checks each; if it takes one, loop in `run.sh`.
9. In the sandbox `run.sh` is PID 1 with a POSIX shell: `kill -9 -1` kills every other process and spares the
   script, and `sleep` exists in the image.
10. The host has `kernel.yama.ptrace_scope` ≥ 1, so a process left by the build cannot attach to the checker.
11. Primed, `!` and `?` theorem names (`foo'`, `bar!`, `baz?`) go end to end: quoted in `run.sh`, found by the
    checker, `pass` in the verdict.
