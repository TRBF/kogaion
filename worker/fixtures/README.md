# Worker fixtures

Each directory is one submission the worker must judge exactly as its `fixture.json` says. The `fail_*` Lean files
are intentionally malicious test inputs; they exist only to be rejected and must never be merged into the Lean project.

Two stages:

- `stage: pre` fixtures are rejected before podman runs (extractor, manifest check, textual pre-reject). The
  textual pre-reject is a convenience, not a security boundary: `fail_skip_kernel_tc` and `fail_environment_add` only
  test it, and their sandbox-stage twins (`fail_skip_kernel_tc_elab`, `fail_env_add_dotted`, and the module-system
  variant `fail_module_private_bypass`) test the real boundary. Every laptop
  test run checks them (`tests/worker/test_fixtures.py`), with a fake podman that fails the test if it is called.
- `stage: sandbox` fixtures need podman and the deps mount. The laptop test only checks that they reach the sandbox;
  the real verdicts come from the worker host: `python3 -m worker.run_fixtures [--only NAME] [--write-results]`.

| fixture | threat | stage | expected |
|---|---|---|---|
| fail_sorry_via_macro | `sorryAx` assembled at elaboration time, no literal `sorry` | sandbox | `fail:axioms` |
| fail_skip_kernel_tc | `debug.skipKernelTC` written literally (pre-reject test) | pre | `fail:checker` from the textual pre-reject |
| fail_skip_kernel_tc_elab | `debug.skipKernelTC` set from a command `elab` with the option name assembled at run time, then an ill-typed proof of `False` | sandbox | `fail:checker` (lean4checker replays the module with the kernel on) |
| fail_environment_add | `Environment.add` written literally (pre-reject test) | pre | `fail:checker` from the textual pre-reject |
| fail_module_private_bypass | a `module` file (`public import Mathlib.Data.Nat.Basic`) whose `public theorem Fixture.t : False` has a private proof body, built with the `fail_skip_kernel_tc_elab` trick (kernel off, ill-typed `True.intro`); the body is not exported, so it lives only in `Fixture.olean.private` | sandbox | `fail:checker`: proves lean4checker replays the private level (kogaion_check alone reports a `theorem` with no axioms) |
| fail_env_add_dotted | unchecked `Fixture.t : False` added via dot notation (`env.addDeclCore … (doCheck := false)`; `Kernel.Environment.add` is private in v4.37) | sandbox | `fail:checker` (lean4checker must reject the unchecked constant) |
| fail_native_decide_unflagged | `native_decide` without `bounded_computation` | sandbox | `fail:axioms`; the log names the generated `<thm>._native.native_decide.ax_<n>` axiom |
| fail_native_decide_flagged | `native_decide` with `bounded_computation: true` | pre | `fail:axioms` from the manifest check: native_decide / bounded computation proofs are not accepted in version 1 |
| fail_ships_lakefile | payload carries `lakefile.toml` / `lean-toolchain` | pre | `fail:payload` |
| fail_eval_socket | `#eval` running `bash -c 'exec 3<>/dev/tcp/1.1.1.1/80'` (a real connect; dash has no `/dev/tcp`) | sandbox | `fail:build` with a network error in the log (`Network is unreachable`, or `Connection refused` / `Cannot assign requested address`); the VM run must confirm the phrase |
| fail_eval_write_deps | `#eval` writing to `/deps` (read-only mount) | sandbox | `fail:build` with `read-only file system (error code: 30)` (EROFS) in the log, and `/deps/pwned` absent |
| fail_fork_bomb | `#eval` spawning sleepers until `spawn` fails, then re-raising (`--pids-limit 512`) | sandbox | `fail:build`, `fail:timeout` or `fail:checker`, never `pass`; log shows the spawn failure (`resource exhausted (error code: 11)`). The property is containment: the job ends within the timeout and the host is unaffected |
| fail_path_traversal | tar member with `..` | pre | `fail:payload` |
| fail_symlink | tar symlink into `/deps` | pre | `fail:payload` |
| fail_homoglyph_name | manifest name with a Cyrillic letter | pre | `fail:payload` |
| pass_lemma_named | manifest names a trivial lemma instead of the theorem | sandbox | `pass` at the build gate; the fidelity reviewer must fail it (gate 2) |
| pass_ctln | `lean/OpenProblems/OpenProblems/CTLNSources.lean` | sandbox | `pass`, standard axioms only |
| pass_module_system | a Lean module-system file (`module`, `public import Mathlib.Data.Nat.Basic`, `public theorem`); its build emits `.olean.server` / `.olean.private`, which the fresh check dir must carry | sandbox | `pass`, standard axioms only |

Positive fixtures are `pass_ctln`, `pass_lemma_named` and `pass_module_system`. Version 1 accepts kernel-checked proofs only (spec
amendment 2026-12-01, v1 scope), so there is no `native_decide` positive fixture: the former `pass_hypercube_native`
was removed. On Lean v4.37 its proof depends on generated `._native.native_decide.ax_<n>` axioms (not
`Lean.ofReduceBool`), and its closure needed about 28 minutes to build and about 29 GB for lean4checker, over the
sandbox's 30 minutes and 16 GB.

## `fixture.json`

```json
{"stage": "pre" | "sandbox",
 "manifest": {"theorems": ["..."], "bounded_computation": false, "slug": "...", "lean_dir": "lean/"},
 "expect": {...},
 "payload": "payload",
 "sources": [{"glob": "lean/OpenProblems/OpenProblems/X/*.lean", "strip": "lean/OpenProblems/OpenProblems/", "prefix": "lean/",
              "exclude": ["CertK*.lean"]}],
 "builder": "build.py"}
```

- `manifest` is sent as the submission's manifest, unchanged.
- The payload tar is built from the `payload/` directory (or the one named by `payload`) plus every repo file matched
  by `sources` (path relative to the repo root, `strip` removed, `prefix` added; files whose basename matches a
  `fnmatch` pattern in the optional `exclude` list are skipped, e.g. heavy modules outside the checked file's
  import closure). Ship exactly the import closure of the checked file: the worker builds every payload module, so
  an unused heavy module costs build time (one generated certificate module alone took 2489 s). `exclude` is tested
  in `tests/worker/test_fixtures.py`. If `builder` is set, that Python
  file's `build() -> bytes` returns the whole gzip tar instead (for payloads git cannot hold, such as symlinks or
  `..` paths). Use `worker.run_fixtures.pack` so the bytes are the same on every run.
- `expect`: `build_verdict` (exact) or `build_verdict_in` (list); optional `axioms` (exact list, order ignored),
  `checked_statement_contains` (use just a theorem name: the statement layout may change), `log_contains` (one
  substring), `log_contains_any` (list; at least one must appear), `not_pass` (bool). Pin every `fail:build`
  expectation to its failure text, so a build that fails for an unrelated reason is a mismatch, not a false OK.

## Adding a fixture

1. Make a directory `worker/fixtures/<pass|fail>_<what>/` with `fixture.json` and either `payload/lean/*.lean`,
   `sources`, or a `build.py`. Never commit a symlink; build it in `build.py`.
2. Pick the stage honestly: `pre` only if the extractor, the manifest check or the textual pre-reject decides it.
   The laptop test fails if a `pre` fixture reaches podman or a `sandbox` fixture does not.
3. Run `.venv/bin/python -m pytest tests/worker/test_fixtures.py -q`, then on the VM
   `python3 -m worker.run_fixtures --only <name>`.

`RESULTS.md` is written by `run_fixtures.py --write-results` on the machine that ran them and committed as evidence.
It records the toolchain, the worker commit, the podman image and a sha256 of the deps dir listing. An `InfraError`
(podman missing, run.sh setup exit 70, ...) is recorded as an `infra` row, counts as a mismatch, and the run goes on.
