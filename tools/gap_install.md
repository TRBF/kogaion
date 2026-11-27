# GAP install (project-local)

- **Version**: GAP 4.16.1 (latest stable release as of 2026-11-27), full "core + packages" tarball
  `gap-4.16.1.tar.gz` from https://github.com/gap-system/gap/releases/tag/v4.16.1
  (606 MB, sha256 df7d116f...7f69 verified; tarball deleted after extraction).
- **Location**: `/data/code/conjecturesgobrr/tools/gap/` (renamed from `gap-4.16.1`; root passed explicitly via `-l`).
- **Wrapper**: `tools/gap.sh` = `gap -l <root> -q "$@"`. Use e.g. `tools/gap.sh script.g < /dev/null`
  (end scripts with `QUIT;`), or pipe commands on stdin.
- **Disk**: 1.7 GB for `tools/gap/` (including build objects). Added `tools/gap/` to `.gitignore`.
- **Build**: `./configure && make -j6` with system GMP + readline, gcc 16.2.1 (~3.5 min).
  Packages: `cd pkg && MAKEFLAGS=-j6 ../bin/BuildPackages.sh` (logs: `tools/gap_buildpkg*.log`, `tools/gap/pkg/log/`).
- **Startup**: ~13 s wall (5 s CPU) for `gap -q` with default autoloaded packages.

## Verification (`tools/gap_verify.g`, output in `tools/gap_verify.out`)
All load (`LoadPackage` = true): smallgrp 1.7.0, transgrp 3.6.5, primgrp 4.0.3, ctbllib 1.3.11,
atlasrep 2.1.12, polycyclic 2.18, anupq 3.3.3, io 4.10.0, grape 4.9.3, digraphs 1.15.0,
browse 1.8.23, autpgrp 1.12.0, sophus 1.27, nq 2.5.11, factint 1.7.0, gapdoc 1.6.10.

- `NumberSmallGroups(256)` = 56092
- `NrTransitiveGroups(12)` = 301, `NrPrimitiveGroups(100)` = 38
- `CharacterTable("M11")` loads; degrees 1,10,10,10,11,16,16,44,45,55
- `Pq(FreeGroup(2): Prime:=2, ClassBound:=3)` -> group of order 2^10 = 1024 (ANUPQ `pq` binary works)
- `NilpotentQuotient(FreeGroup(2),3)` works (nq binary built).

## Availability check (`tools/gap_availability.g`): 173 packages, 166 available
Unavailable / failed to build (none needed for finite group work):
- `cddinterface` — needs system cddlib (`setoper.h` missing); hence also `nconvex`.
- `normalizinterface` — bundled Normaliz C++ build was slow; killed deliberately.
- `4ti2interface` — needs external 4ti2 binaries.
- `xgap` (needs X11 build), and `itc` (depends on xgap).
- `semigroups` — libsemigroups C++ build: the `init-*.cpp` template units did not finish
  compiling within ~30 min each under gcc 16 at -j6; abandoned (partial objects in `pkg/semigroups/gen`).
  To retry: `cd tools/gap/pkg/semigroups && make -j6` (resumes).
- Python bindings (`passagemath-gap` etc.) not installed — not needed; call GAP via `tools/gap.sh`.
