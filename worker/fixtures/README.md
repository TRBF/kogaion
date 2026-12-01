# Worker fixtures

Each directory is one submission the worker must judge exactly as its `fixture.json` says. The `fail_*` Lean files
are intentionally malicious test inputs; they exist only to be rejected and must never be merged into the Lean project.

Two stages:

- `stage: pre` fixtures are rejected before podman runs (extractor, manifest check, textual pre-reject). Every laptop
  test run checks them (`tests/worker/test_fixtures.py`), with a fake podman that fails the test if it is called.
- `stage: sandbox` fixtures need podman and the deps mount. The laptop test only checks that they reach the sandbox;
  the real verdicts come from the VM: `python3 -m worker.run_fixtures [--only NAME] [--write-results]`.

| fixture | threat | stage | expected |
|---|---|---|---|
| fail_sorry_via_macro | `sorryAx` assembled at elaboration time, no literal `sorry` | sandbox | `fail:axioms` |
| fail_skip_kernel_tc | `debug.skipKernelTC` | pre | `fail:checker` (pre-reject; lean4checker would also catch it) |
| fail_environment_add | `Environment.add` of an unchecked constant | pre | `fail:checker` |
| fail_native_decide_unflagged | `native_decide` without `bounded_computation` | sandbox | `fail:axioms` |
| fail_ships_lakefile | payload carries `lakefile.toml` / `lean-toolchain` | pre | `fail:payload` |
| fail_eval_socket | `#eval` reaching for the network (`--network none`) | sandbox | `fail:build` |
| fail_eval_write_deps | `#eval` writing to `/deps` (read-only mount) | sandbox | `fail:build` and `/deps/pwned` absent |
| fail_fork_bomb | `#eval` spawning a fork bomb (`--pids-limit 512`) | sandbox | `fail:build`, `fail:checker` or `fail:timeout`, never `pass` |
| fail_path_traversal | tar member with `..` | pre | `fail:payload` |
| fail_symlink | tar symlink into `/deps` | pre | `fail:payload` |
| fail_homoglyph_name | manifest name with a Cyrillic letter | pre | `fail:payload` |
| pass_lemma_named | manifest names a trivial lemma instead of the theorem | sandbox | `pass` at the build gate; the fidelity reviewer must fail it (gate 2) |
| pass_ctln | `lean/OpenProblems/OpenProblems/CTLNSources.lean` | sandbox | `pass`, standard axioms only |
| pass_hypercube_native | `HypercubeFactorizationNative.lean` + its 111 modules, `bounded_computation` | sandbox | `pass` with `Lean.ofReduceBool` |

## `fixture.json`

```json
{"stage": "pre" | "sandbox",
 "manifest": {"theorems": ["..."], "bounded_computation": false, "slug": "...", "lean_dir": "lean/"},
 "expect": {...},
 "payload": "payload",
 "sources": [{"glob": "lean/OpenProblems/OpenProblems/X.lean", "strip": "lean/OpenProblems/OpenProblems/", "prefix": "lean/"}],
 "builder": "build.py"}
```

- `manifest` is sent as the submission's manifest, unchanged.
- The payload tar is built from the `payload/` directory (or the one named by `payload`) plus every repo file matched
  by `sources` (path relative to the repo root, `strip` removed, `prefix` added). If `builder` is set, that Python
  file's `build() -> bytes` returns the whole gzip tar instead (for payloads git cannot hold, such as symlinks or
  `..` paths). Use `worker.run_fixtures.pack` so the bytes are the same on every run.
- `expect`: `build_verdict` (exact) or `build_verdict_in` (list); optional `axioms` (exact list, order ignored),
  `checked_statement_contains` (use just a theorem name: the statement layout may change), `log_contains`,
  `not_pass` (bool).

## Adding a fixture

1. Make a directory `worker/fixtures/<pass|fail>_<what>/` with `fixture.json` and either `payload/lean/*.lean`,
   `sources`, or a `build.py`. Never commit a symlink; build it in `build.py`.
2. Pick the stage honestly: `pre` only if the extractor, the manifest check or the textual pre-reject decides it.
   The laptop test fails if a `pre` fixture reaches podman or a `sandbox` fixture does not.
3. Run `.venv/bin/python -m pytest tests/worker/test_fixtures.py -q`, then on the VM
   `python3 -m worker.run_fixtures --only <name>`.

`RESULTS.md` is written by `run_fixtures.py --write-results` on the machine that ran them and committed as evidence.
