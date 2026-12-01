# Worker fixture results

Date: 2026-12-01. Toolchain: leanprover/lean4:v4.37.0-rc1 / mathlib 31ce06eaadf4a200c0e1407c5f10953cf606b8f8.

Worker commit: `unknown`. Image: `localhost/kogaion-sandbox:bookworm`. Deps listing sha256: `4649d7e8f53b3def307511b12cc5809ba1a891aaba0a6516178b5e07d3879e53` (sorted `path size` lines under /opt/kogaion/deps).

Note: `worker_commit()` reports `unknown` when `worker.run_fixtures` is invoked as the unprivileged `kogaion-worker`
user against the root-owned checkout (`git rev-parse` fails with "dubious ownership"; it is not given
`-c safe.directory`, unlike the root-run steps in `vm_worker_remote.sh`). The checked-out HEAD for this run was
confirmed separately: `8fe543d248da38d48371afd0d33f2824f36167c5` (branch `main`). `--write-results` also cannot
write this file directly as `kogaion-worker` (it is root-owned, mode 644); this run's output was written back by
a human/operator step after copying the printed rows.

| fixture | stage | expected | actual | time | result |
|---|---|---|---|---|---|
| fail_env_add_dotted | sandbox | `fail:checker` | `fail:checker` | 19s | ok |
| fail_environment_add | pre | `fail:checker` | `fail:checker` | 0s | ok |
| fail_eval_socket | sandbox | `fail:build` | `fail:build` | 9s | ok |
| fail_eval_write_deps | sandbox | `fail:build` | `fail:build` | 9s | ok |
| fail_fork_bomb | sandbox | `fail:build or fail:timeout or fail:checker` | `fail:build` | 11s | ok |
| fail_homoglyph_name | pre | `fail:payload` | `fail:payload` | 0s | ok |
| fail_module_private_bypass | sandbox | `fail:checker` | `fail:checker` | 10s | ok |
| fail_native_decide_flagged | pre | `fail:axioms` | `fail:axioms` | 0s | ok |
| fail_native_decide_unflagged | sandbox | `fail:axioms` | `fail:axioms` | 21s | ok |
| fail_path_traversal | pre | `fail:payload` | `fail:payload` | 0s | ok |
| fail_ships_lakefile | pre | `fail:payload` | `fail:payload` | 0s | ok |
| fail_skip_kernel_tc | pre | `fail:checker` | `fail:checker` | 0s | ok |
| fail_skip_kernel_tc_elab | sandbox | `fail:checker` | `fail:checker` | 25s | ok |
| fail_sorry_via_macro | sandbox | `fail:axioms` | `fail:axioms` | 21s | ok |
| fail_symlink | pre | `fail:payload` | `fail:payload` | 0s | ok |
| pass_ctln | sandbox | `pass` | `pass` | 32s | ok |
| pass_lemma_named | sandbox | `pass` | `pass` | 21s | ok |
| pass_module_system | sandbox | `pass` | `pass` | 11s | ok |
