#!/usr/bin/env bash
# One-command setup for the research lab.
#   ./setup.sh            core tier: Python venv, cadical, kissat, drat-trim, nauty
#   ./setup.sh --lean     + Lean 4 toolchain and Mathlib (~8 GB, ~15 min)
#   ./setup.sh --gap      + GAP 4.16.1 with packages (~1.7 GB, ~10 min)
#   ./setup.sh --all      everything
#   ./setup.sh --check    only probe what is installed (writes tools/manifest.json)
#   ./setup.sh --dry-run  print the commands a tier would run, do nothing
# Idempotent: existing installs are skipped. Linux first; macOS with Homebrew is best-effort.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT"

LEAN=0; GAP=0; CHECK_ONLY=0; DRY=0
for a in "$@"; do case "$a" in
  --lean) LEAN=1;; --gap) GAP=1;; --all) LEAN=1; GAP=1;;
  --check) CHECK_ONLY=1;; --dry-run) DRY=1;;
  -h|--help) sed -n '2,9p' "$0"; exit 0;;
  *) echo "unknown flag $a"; exit 1;;
esac; done

run() { echo "+ $*"; [ "$DRY" = 1 ] || "$@"; }
have() { command -v "$1" >/dev/null 2>&1; }
need() { for c in "$@"; do have "$c" || { echo "missing system tool: $c (install it with your package manager)"; exit 1; }; done; }
# python3 on Linux/macOS; plain python on Windows (Git Bash). Venv layout differs too.
PY="${PYTHON:-}"
if [ -z "$PY" ]; then for c in python3 python; do command -v "$c" >/dev/null 2>&1 && "$c" -c "import sys; sys.exit(0 if sys.version_info>=(3,12) else 1)" 2>/dev/null && { PY="$c"; break; }; done; fi
[ -n "$PY" ] || { echo "Python 3.12 or newer is required (python3/python not found or too old)."; exit 1; }
venv_py() { if [ -x .venv/bin/python ]; then echo .venv/bin/python; elif [ -x .venv/Scripts/python.exe ]; then echo .venv/Scripts/python.exe; fi; }
JOBS="$(nproc 2>/dev/null || sysctl -n hw.ncpu 2>/dev/null || echo 4)"

core() {
  need git "$PY"
  [ -n "$(venv_py)" ] || run "$PY" -m venv .venv
  VPY="$(venv_py)"
  run "$VPY" -m pip install -q -r requirements.txt
  mkdir -p tools
  if ! have gcc || ! have make; then
    echo "gcc/make not found: skipping the compiled solvers (cadical, kissat, drat-trim, nauty)."
    echo "The Python tier still works (pysat bundles CaDiCaL); agents read tools/manifest.json and adapt."
    return 0
  fi
  if [ ! -x tools/cadical/build/cadical ]; then
    [ -d tools/cadical ] || run git clone -q --depth 1 https://github.com/arminbiere/cadical tools/cadical
    (cd tools/cadical && run ./configure && run make -j"$JOBS")
  fi
  if [ ! -x tools/kissat/build/kissat ]; then
    [ -d tools/kissat ] || run git clone -q --depth 1 https://github.com/arminbiere/kissat tools/kissat
    (cd tools/kissat && run ./configure && run make -j"$JOBS")
  fi
  if [ ! -x tools/drat-trim/drat-trim ]; then
    [ -d tools/drat-trim ] || run git clone -q --depth 1 https://github.com/marijnheule/drat-trim tools/drat-trim
    # drat-trim's makefile forces -std=c99, which hides getc_unlocked on recent glibc/gcc; build with gnu99.
    (cd tools/drat-trim && run gcc drat-trim.c -std=gnu99 -O2 -o drat-trim)
  fi
  if [ ! -x tools/nauty2_8_9/geng ]; then
    [ -f tools/nauty.tar.gz ] || run curl -fsSL -o tools/nauty.tar.gz https://pallini.di.uniroma1.it/nauty2_8_9.tar.gz
    [ -d tools/nauty2_8_9 ] || run tar -xzf tools/nauty.tar.gz -C tools
    (cd tools/nauty2_8_9 && run ./configure && run make -j"$JOBS")
  fi
}

lean() {
  need curl
  if [ ! -x "$HOME/.elan/bin/lake" ]; then
    run bash -c 'curl -fsSL https://raw.githubusercontent.com/leanprover/elan/master/elan-init.sh | sh -s -- -y --default-toolchain none'
  fi
  export PATH="$HOME/.elan/bin:$PATH"
  # Mathlib is fetched prebuilt via `lake exe cache get`; building it from source takes hours.
  (cd lean/OpenProblems && run lake exe cache get && run lake build)
}

gap() {
  # Mirrors tools/gap_install.md: GAP 4.16.1 "core + packages" tarball, built in place.
  need curl tar make gcc
  if [ ! -x tools/gap/gap ]; then
    local url="https://github.com/gap-system/gap/releases/download/v4.16.1/gap-4.16.1.tar.gz"
    [ -f tools/gap-4.16.1.tar.gz ] || run curl -fL -o tools/gap-4.16.1.tar.gz "$url"
    run tar -xzf tools/gap-4.16.1.tar.gz -C tools
    run mv tools/gap-4.16.1 tools/gap
    (cd tools/gap && run ./configure && run make -j"$JOBS")
    (cd tools/gap/pkg && MAKEFLAGS=-j"$JOBS" run ../bin/BuildPackages.sh)
    [ "$DRY" = 1 ] || rm -f tools/gap-4.16.1.tar.gz
  fi
}

if [ "$CHECK_ONLY" = 0 ]; then
  core
  [ "$LEAN" = 1 ] && lean
  [ "$GAP" = 1 ] && gap
fi
echo
VPY="$(venv_py)"; if [ -n "$VPY" ]; then "$VPY" scripts/doctor.py; else "$PY" scripts/doctor.py; fi
