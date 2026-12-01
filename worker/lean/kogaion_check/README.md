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
| `KOGAION_TYPE <name> :: <type>` | the type, pretty printed with default options (readable form) |
| `KOGAION_TYPE_RAW <name> :: <type>` | the type with `pp.all true`, `pp.notation false`, `pp.unicode.fun false` (reference form) |
| `KOGAION_TYPE_HASH <name> :: <hex>` | `Expr.hash` of the type, lowercase hex |
| `KOGAION_AXIOMS <name> :: a, b, c` | the sorted axioms the constant depends on (`collectAxioms`), nothing after `::` when there are none |

or `KOGAION_MISSING <name>` when the constant does not exist, or `KOGAION_BADNAME <raw>` when the argument is not a
plain dotted name. Any exception prints `KOGAION_ERROR <message>` and exits 3. Exit codes: 0 all found, 1 some
name missing or malformed, 2 bad usage, 3 error.

Every record is exactly one line (line breaks and the indentation after them become one space). Lines over
20,000 characters are cut and end in ` …`; the hash and axiom lines are never cut.

Because extensions are not loaded, the readable form uses Lean's builtin delaborators only: notation declared in
Lean's own `Init` or in Mathlib (for example `+` or `∑`) may print as the underlying function application. The
reviewer sees it as the "readable form"; the raw form and the hash are the reference.

## What counts as a pass

The verdict accepts a name only when its kind is exactly `theorem` (no `unsafe`, no `partial`). Definitions,
axioms, opaques and the rest are `fail:axioms`, including under `bounded_computation`: a `native_decide` proof is
still a theorem, so this stays simple. The axiom rule is unchanged: everything must be in `{propext,
Classical.choice, Quot.sound}`, plus `Lean.ofReduceBool` when the manifest sets `bounded_computation: true`.

## Build (on the worker VM)

Lean core only, no other packages. From this directory, with the toolchain in `lean-toolchain` (a byte-identical
copy of `lean/OpenProblems/lean-toolchain`):

    lake build kogaion_check
    install -m 0755 .lake/build/bin/kogaion_check "$KOGAION_DEPS_DIR/kogaion_check"

`run.sh` calls it as `lake env /deps/kogaion_check OpenProblems.Sub.<tag> <names...>` from a fresh project
directory holding only the worker's pins, the read-only packages and the submission's module `.olean` files, after
lean4checker has re-checked those same files. Rebuild it whenever the pinned toolchain changes.

## Checks for the first VM build

The program was written without a Lean toolchain at hand. On the first build, confirm:

1. It compiles with the pinned toolchain; fix any moved API name (the header of `KogaionCheck.lean` lists them).
2. `importModules (loadExts := false)` loads a Mathlib-importing module, and `PrettyPrinter.ppExpr` works in that
   environment for both option sets (no panic, no "unknown ... extension" error).
3. On a small fixture: a theorem prints `KIND theorem`, a `def` prints `definition`, an `axiom` prints `axiom`,
   a `partial def` and an `unsafe def` carry their suffix, a missing name prints the missing record and exit 1.
4. `KOGAION_AXIOMS` matches `#print axioms` for the same constant (including `sorryAx` and `Lean.ofReduceBool`).
5. The output dir assumption in `worker/jobdir.py` (`OLEAN_DIR = .lake/build/lib/lean`) matches where Lake writes
   the root package's `.olean` files for this toolchain, and `lake env` works in the fresh `/work/check` project.
