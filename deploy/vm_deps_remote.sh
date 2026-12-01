#!/usr/bin/env bash
# Build KOGAION_DEPS_DIR in the layout worker/README.md requires (toolchain/ packages/ lean4checker kogaion_check) from a
# checkout of this repo whose lean/OpenProblems was already built with the pinned Mathlib. Run as root on the worker host:
#   bash vm_deps_remote.sh <checkout with built lean/OpenProblems/.lake> <deps dir> [<checkout with worker/lean/kogaion_check>]
# The third argument (default: the first) is where kogaion_check's source is taken from, normally the worker's own
# checkout (VM_REPO_DIR), so the program matches the worker code that parses its records; if it has no
# worker/lean/kogaion_check yet (first install), the first checkout is used.
# Re-runnable: parts that already exist are kept; kogaion_check is rebuilt when its source changed.
# Everything ends world-readable (the sandbox runs as uid 65534).
set -euo pipefail
HUNT="${1:?checkout with a built lean/OpenProblems}"; DEPS="${2:?deps dir}"; SRC="${3:-$HUNT}"
LEAN="$HUNT/lean/OpenProblems"
owner="$(stat -c %U "$HUNT")"; home="$(getent passwd "$owner" | cut -d: -f6)"
pin="$(tr -d '[:space:]' < "$LEAN/lean-toolchain")"                       # leanprover/lean4:v4.37.0-rc1
tc_dir="$home/.elan/toolchains/$(printf '%s' "$pin" | sed 's#/#--#; s#:#---#')"   # leanprover--lean4---v4.37.0-rc1
[ -x "$tc_dir/bin/lean" ] || { echo "toolchain $tc_dir not found; run 'lake build' in $LEAN as $owner first" >&2; exit 3; }
[ -d "$LEAN/.lake/packages/mathlib/.lake/build" ] || { echo "no built Mathlib under $LEAN/.lake/packages" >&2; exit 3; }
install -d -m 755 "$DEPS"
[ -d "$DEPS/toolchain" ] || cp -a "$tc_dir" "$DEPS/toolchain"
[ -d "$DEPS/packages" ]  || cp -a "$LEAN/.lake/packages" "$DEPS/packages"
if [ ! -x "$DEPS/lean4checker" ]; then
  if [ -x "$DEPS/toolchain/bin/leanchecker" ]; then
    # lean4checker was upstreamed into Lean core as `leanchecker` (same CLI: module names, --fresh) and its own repo
    # stops at v4.29 tags. A relative symlink keeps the binary's $ORIGIN/../lib/lean shared libraries resolvable.
    ln -sfn toolchain/bin/leanchecker "$DEPS/lean4checker"
  else
    tag="${pin##*:}"; tmp="$(mktemp -d)"
    git clone -q --depth 1 --branch "$tag" https://github.com/leanprover/lean4checker "$tmp/lean4checker" \
      || { echo "lean4checker has no tag $tag; pick the closest tag built with the same toolchain and set tag= here" >&2; exit 3; }
    (cd "$tmp/lean4checker" && PATH="$DEPS/toolchain/bin:$PATH" lake build >/dev/null)
    install -m 755 "$tmp/lean4checker/.lake/build/bin/lean4checker" "$DEPS/lean4checker"; rm -rf "$tmp"
  fi
fi
# the worker's own trust root (worker/lean/kogaion_check/README.md), Lean core only, built with the same pinned toolchain
[ -f "$SRC/worker/lean/kogaion_check/lakefile.toml" ] || SRC="$HUNT"
KC="$SRC/worker/lean/kogaion_check"
[ -f "$KC/lakefile.toml" ] || { echo "no $KC; pull main (plan 2) in $SRC first" >&2; exit 3; }
cmp -s "$KC/lean-toolchain" "$LEAN/lean-toolchain" || { echo "$KC/lean-toolchain differs from the pinned $LEAN/lean-toolchain" >&2; exit 3; }
if [ ! -x "$DEPS/kogaion_check" ] || [ "$(cat "$DEPS/kogaion_check.src.sha256" 2>/dev/null)" != "$(sha256sum "$KC/KogaionCheck.lean" | cut -d" " -f1)" ]; then  # rebuild when the source changed
  tmp="$(mktemp -d)"; cp -a "$KC" "$tmp/kogaion_check"; rm -rf "$tmp/kogaion_check/.lake"
  (cd "$tmp/kogaion_check" && PATH="$DEPS/toolchain/bin:$PATH" lake build kogaion_check) || { echo "kogaion_check build failed (source $KC)" >&2; rm -rf "$tmp"; exit 4; }
  install -m 0755 "$tmp/kogaion_check/.lake/build/bin/kogaion_check" "$DEPS/kogaion_check"; rm -rf "$tmp"
  sha256sum "$KC/KogaionCheck.lean" | cut -d" " -f1 > "$DEPS/kogaion_check.src.sha256"
fi
chown -R root:root "$DEPS"; chmod -R a+rX,go-w "$DEPS"   # root-owned: the research user must not be able to change the trust root
du -shL "$DEPS"/* | sed 's/^/  /'
"$DEPS/toolchain/bin/lean" --version
echo "kogaion_check source: $KC ($(cat "$DEPS/kogaion_check.src.sha256"))"
