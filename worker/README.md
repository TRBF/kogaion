# kogaion worker

The worker takes Lean submissions from the shared ledger, rebuilds each one inside a locked-down podman container,
and posts a verdict: `pass`, or one `fail:*` reason. It is plain Python 3.12 (standard library only, no venv) run by
systemd. Nothing in it is tied to a cloud provider: any Linux machine with rootless podman and about 16 GB of RAM to
spare for a build will do.

## What happens to one job

1. Lease a job from the API, check the payload's sha256, unpack it with strict limits (`extractor.py`).
2. Reject obvious problems early (`sorry`, `unsafe`, `extern`, ...) with a plain message (`prereject.py`).
3. Write a job directory: the lab's own pin files plus only the submission's `lean/**/*.lean` files, renamed to
   `OpenProblems.Sub.<tag>.*` (`jobdir.py`).
4. Run one container (no network, read-only root, uid 65534, 16 GB, 8 CPUs, 512 processes, 30 minutes) with three steps:
   - `lake build` of the submission,
   - `lean4checker` on the built modules,
   - `kogaion_check`, the worker's own precompiled program, which prints each manifest theorem's statement and axioms.
5. Decide the verdict from the worker's own markers and `kogaion_check` records only (`verdict.py`), post it with
   the lease token, delete the job directory.

## What passes (version 1)

Version 1 accepts kernel-checked proofs only. Every manifest name must be a plain `theorem` whose axioms are among
`propext`, `Classical.choice` and `Quot.sound`; that set is the same for every submission.

- `native_decide` is not accepted. On Lean v4.37 it adds per-theorem axioms named
  `<thm>._native.native_decide.ax_<n>` (not `Lean.ofReduceBool`), and a submission could declare such an axiom
  itself, so they cannot be allowed by name. They end `fail:axioms`.
- `bounded_computation` stays in the manifest schema (it must be a boolean), but `true` ends `fail:axioms` in the
  manifest check, before the sandbox, so no build time is spent on it. The detail says that native_decide / bounded
  computation proofs are not accepted in version 1.
- Future work: a worker-owned check of the generated axiom statements (re-evaluating each `decide P = true` claim),
  and limits that fit large native closures, before such proofs can pass.

If the worker itself is at fault (pins unreadable, job directory not writable, podman missing or exiting 125, or
the container's setup step exiting 70), it posts nothing. Exit 70 always means infrastructure, never a verdict
about the submission. The lease then runs out and the API hands the job out again (and gives up after 3 tries).

## Setup

- `/usr/bin/python3` on the host must be Python 3.12 or newer (the runner is plain stdlib Python 3.12+, no venv).
- A dedicated unprivileged user (say `kogaion-worker`) for which `podman run --rm docker.io/library/debian:bookworm-slim true` works.
- The sandbox image needs `git` (`lake build` runs it on every package in `/deps/packages`) as well as `bash` and
  `sleep`: build `worker/sandbox.Containerfile` as the worker user (`podman build -t localhost/kogaion-sandbox:bookworm
  -f worker/sandbox.Containerfile <empty dir>`) and set `KOGAION_PODMAN_IMAGE=localhost/kogaion-sandbox:bookworm`.
- `KOGAION_LEAN_ROOT`: a checkout of this repository's `lean/OpenProblems` on `main`. Only `lakefile.toml`,
  `lake-manifest.json` and `lean-toolchain` are read.
- `KOGAION_DEPS_DIR`, mounted read-only at `/deps` in every container. Everything in it must be world-readable:
  - `toolchain/`: the elan toolchain directory for the pinned Lean (`bin/lean`, `bin/lake`, `lib/`);
  - `packages/`: a copy of `lean/OpenProblems/.lake/packages` taken after a successful `lake build` with the pinned manifest;
  - `lean4checker`: the `lean4checker` executable built with the same toolchain (from v4.29 on, Lean ships it as
    `toolchain/bin/leanchecker`; a relative symlink `lean4checker -> toolchain/bin/leanchecker` does);
  - `kogaion_check`: built from `worker/lean/kogaion_check/` with the same toolchain (see its README).
- `/etc/kogaion/worker.env`, copied from `worker/worker.env.example`: root-owned, `chmod 0640`, group = the worker
  user's group. The worker key belongs to a lab with role `worker`.
- The user unit `worker/systemd/kogaion-worker.service`; the install commands are at the top of the file.
- cgroup v2 controller delegation for the worker's user slice: rootless `podman run --cpus/--memory/--pids-limit`
  fails (exit 125) without it. As root, write `/etc/systemd/system/user@.service.d/kogaion-delegate.conf` with
  `[Service]` and `Delegate=cpu cpuset memory pids io`, run `systemctl daemon-reload`, and restart the worker user's
  manager (`systemctl restart user@<uid>.service`); `cat /sys/fs/cgroup/user.slice/user-<uid>.slice/cgroup.controllers`
  must then list those controllers.
- Exit code 2 from the runner is a configuration error, including the API rejecting the worker key (401/403) three
  times in a row (logged as `worker key rejected`); the unit does not restart on it. Fix the key, then restart.

## Checking an installation

    python3 -m worker.run_fixtures            # adversarial and positive fixtures; every row must say ok
    journalctl --user -u kogaion-worker -f    # as the worker user

## Headless reviews

`worker/review_job.py` runs separately from the worker: on the reference instance as the GitHub Actions workflow
`.github/workflows/review.yml` (hourly, reports pushed to the `review-reports` branch), or by hand anywhere with the
variables in `worker/review.env.example`. It only writes report files; a maintainer applies them by hand with
`scripts/ledger.py review`.
