"""Builds the per-job Lean project: worker-owned pins, the submission's modules under OpenProblems.Sub.<tag>.*,
and the sandbox run script. The last step runs the precompiled worker-owned checker `/deps/kogaion_check`
(worker/lean/kogaion_check), never a Lean file elaborated in the submission's environment. Standard library only.

Security notes.
- Only `lean/**/*.lean` entries of the payload are used; everything else (including any lakefile, manifest or
  toolchain file the payload carries) is ignored. `lakefile.toml`, `lake-manifest.json`, `lean-toolchain` are copied
  from the worker's pinned checkout (`lean_root`). Its `[[lean_lib]] OpenProblems` has the default root
  `OpenProblems`, so every `OpenProblems.Sub.<tag>.*` module belongs to that lib without any lakefile change.
- Imports are rewritten only in the Lean header, mirroring how Lean itself parses one: after whitespace and
  comments, an optional leading `module` line (kept verbatim, at most once, only before the first import), then a
  run of import commands `[public|private] [meta] import [all] <Name>`, modifiers and `all` kept verbatim, each on
  one line. Each imported name must be a payload module (rewritten to `OpenProblems.Sub.<tag>.<M>`) or start with
  an external root (kept); anything else is a RewriteError. Header forms this parser does not model fail closed:
  `prelude` (a submission must import Init, so it cannot redeclare core axioms), `module` after an import or
  twice, modifiers out of Lean's order, split across lines or separated by comments (Lean reads a comment as
  whitespace, so the header never ends on a modifier run that reaches `import`), «» names, block comments on an
  import line. Mixing module and non-module files is not policed here; `lake build` decides. A leading U+FEFF
  (BOM) is dropped before the scan, and the first non-whitespace character must be ASCII, so no invisible prefix
  can hide an `import` line from the scan.
- Every name written into run.sh is validated against a strict ASCII regex first (DOTTED_NAME, which
  worker/pipeline.py imports), so Unicode homoglyphs cannot reach the checker's argv, and is then written inside
  double quotes: DOTTED_NAME's alphabet (letters, digits, `_ ' ! ? .`) has none of the characters that are special
  inside "..." (`$`, backtick, `\\`, `"`), and the quotes stop `'` from opening a quote and `?` from globbing.
- run.sh treats everything the build step leaves under /work as hostile (the build elaborates submission code, which
  can write files and leave processes behind). Before lean4checker it kills every other process in the container
  and builds a fresh /work/check project from the worker-owned pins, the read-only packages, and only the
  submission's own module .olean files (regular files, copied), so lean4checker and kogaion_check read exactly the
  same files and nothing the build planted (a lakefile.lean, a shadowing Mathlib olean, an extra Sub module) is seen."""
import os, re, uuid
from pathlib import Path
from .extractor import PayloadError

EXTERNAL_ROOTS = {"Mathlib", "Lean", "Init", "Std", "Batteries", "Aesop", "Qq", "ProofWidgets", "Plausible", "LeanSearchClient", "ImportGraph", "Cli"}
MODULE_SEGMENT = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")                       # file/dir names -> module segments
IDENT = r"[A-Za-z_][A-Za-z0-9_'!?]*"
DOTTED_NAME = re.compile(rf"{IDENT}(?:\.{IDENT})*")                          # manifest theorem names, ASCII only (fullmatch)
_MOD_IDENT = r"[A-Za-z_][A-Za-z0-9_']*"
IMPORT_NAME = re.compile(rf"{_MOD_IDENT}(?:\.{_MOD_IDENT})*")                 # imported module names, ASCII only
TAG = re.compile(r"S[0-9a-f]+")
PIN_FILES = ("lakefile.toml", "lake-manifest.json", "lean-toolchain")
OLEAN_DIR = ".lake/build/lib/lean"   # Lake's olean output dir for the root package (checked by the VM fixture run)
BOM = "\ufeff"
_IMPORT_KW = re.compile(r"import(?![A-Za-z0-9_'.!?])")
_MODULE_KW = re.compile(r"module(?![A-Za-z0-9_'.!?])")
_IMPORT_CMD = re.compile(r"(?:(?:public|private)[ \t]+)?(?:meta[ \t]+)?import(?![A-Za-z0-9_'.!?])")  # Lean's modifier order
_UNSUPPORTED_HEADER = re.compile(r"(?:module|prelude)(?![A-Za-z0-9_'.!?])")
_MODIFIER_KW = re.compile(r"(?:public|private|meta)(?![A-Za-z0-9_'.!?])")

class RewriteError(Exception):
    pass

def job_tag(submission_id: str) -> str:
    return "S" + uuid.UUID(submission_id).hex[:12]   # ValueError on anything that is not a UUID

def _check_tag(tag: str) -> str:
    if not isinstance(tag, str) or not TAG.fullmatch(tag):
        raise ValueError(f"bad job tag: {tag!r}")
    return tag

def module_of(rel_path: str) -> str:
    if not (rel_path.startswith("lean/") and rel_path.endswith(".lean")):
        raise PayloadError(f"not a lean/**/*.lean path: {rel_path!r}")
    segs = rel_path[len("lean/"):-len(".lean")].split("/")
    for s in segs:
        if not MODULE_SEGMENT.fullmatch(s):
            raise PayloadError(f"file name is not a Lean module segment: {rel_path!r} ({s!r})")
    return ".".join(segs)

def resolve_import(name: str, tag: str, local_modules: set[str]):
    """Local module (imported as `M` or `OpenProblems.M`) -> `OpenProblems.Sub.<tag>.M`; external root -> None (keep)."""
    if not IMPORT_NAME.fullmatch(name):
        raise RewriteError(f"unsupported import name {name!r}")
    hits = [m for m in local_modules if name == m or name == "OpenProblems." + m]
    if len(hits) == 1:
        return f"OpenProblems.Sub.{tag}.{hits[0]}"
    if len(hits) > 1:
        raise RewriteError(f"ambiguous import {name}: matches {sorted(hits)}")
    if name.split(".")[0] in EXTERNAL_ROOTS:
        return None
    raise RewriteError(f"unresolved import {name}: not in the payload and not a Mathlib/Lean library")

def _skip_ws_and_comments(src: str, i: int) -> int:
    n = len(src)
    while i < n:
        if src[i].isspace():
            i += 1
        elif src.startswith("--", i):
            j = src.find("\n", i)
            i = n if j < 0 else j + 1
        elif src.startswith("/-", i):
            depth, i = 1, i + 2
            while depth:
                if i >= n:
                    raise RewriteError("unterminated block comment in the Lean header")
                if src.startswith("/-", i):
                    depth, i = depth + 1, i + 2
                elif src.startswith("-/", i):
                    depth, i = depth - 1, i + 2
                else:
                    i += 1
        else:
            break
    return i

def _modifiers_reach_import(src: str, j: int) -> bool:
    """True if a run of `public`/`private`/`meta` at j, separated by any whitespace or comments (Lean treats a comment
    as whitespace between tokens), is followed by `import`: an import command in a form the strict one-line
    `_IMPORT_CMD` does not model, so the header must not end there. A run followed by anything else (`public theorem`,
    `private def`, `meta def`) is an ordinary command and ends the header."""
    k = j
    while m := _MODIFIER_KW.match(src, k):
        k = _skip_ws_and_comments(src, m.end())
    return k != j and _IMPORT_KW.match(src, k) is not None

def rewrite_imports(src: str, tag: str, local_modules: set[str]) -> str:
    _check_tag(tag)
    if src.startswith(BOM):
        src = src[len(BOM):]
    first = next((c for c in src if not c.isspace()), "")
    if first and not first.isascii():
        raise RewriteError(f"the first non-whitespace character must be ASCII, got U+{ord(first):04X}")
    out, i, seen_module, seen_import = [], 0, False, False
    while True:
        j = _skip_ws_and_comments(src, i)
        out.append(src[i:j])
        if not seen_module and not seen_import and _MODULE_KW.match(src, j):
            seen_module, i = True, j + len("module")
            out.append("module")
            continue
        cmd = _IMPORT_CMD.match(src, j)
        if not cmd:
            if _UNSUPPORTED_HEADER.match(src, j) or _modifiers_reach_import(src, j):
                raise RewriteError(f"unsupported Lean header form at offset {j}: {src[j:j + 40]!r}")
            out.append(src[j:])
            return "".join(out)
        seen_import = True
        end = src.find("\n", j)
        end = len(src) if end < 0 else end
        line = src[j:end]
        prefix = " ".join(cmd.group(0).split())          # e.g. "public meta import", whitespace normalized
        body = src[cmd.end():end]
        if "--" in body:
            body = body[:body.index("--")]
        if "/-" in body or "-/" in body:
            raise RewriteError(f"block comment on an import line: {line!r}")
        names = body.split()
        if names and names[0] == "all":                  # `import all M`: `all` is a keyword before the name
            prefix, names = prefix + " all", names[1:]
        if not names:
            raise RewriteError(f"empty import: {line!r}")
        if prefix != "import" and len(names) != 1:       # the module-system forms take exactly one name
            raise RewriteError(f"one module name per `{prefix}` line: {line!r}")
        out.append("\n".join(f"{prefix} {resolve_import(n, tag, local_modules) or n}" for n in names))
        i = end

def _check_names(theorems: list[str]) -> list[str]:
    if not isinstance(theorems, list) or not theorems:
        raise PayloadError("manifest lists no theorem names")
    for t in theorems:
        if not isinstance(t, str) or not DOTTED_NAME.fullmatch(t):
            raise PayloadError(f"theorem name is not a dotted ASCII identifier: {t!r}")
    dups = sorted({t for t in theorems if theorems.count(t) > 1})
    if dups:
        raise PayloadError(f"duplicate theorem names in the manifest: {dups}")
    return theorems

def _check_modules(local_modules: set[str]) -> list[str]:
    for m in local_modules:
        if not all(MODULE_SEGMENT.fullmatch(s) for s in m.split(".")):
            raise PayloadError(f"bad module name {m!r}")
    return sorted(local_modules)

def umbrella(tag: str, local_modules: set[str]) -> str:
    _check_tag(tag)
    return "".join(f"import OpenProblems.Sub.{tag}.{m}\n" for m in _check_modules(local_modules))

OLEAN_PARTS = (".olean", ".olean.server", ".olean.private")

def _carry_olean(rel: str) -> str:
    """Carry one submission module's compiled parts into the check dir: `<rel>.olean` (required), and the module
    system's `<rel>.olean.server` and `<rel>.olean.private` when present (a `module` file compiles to all three, and
    lean4checker / kogaion_check must load all of them; a non-module file has only the `.olean`, so their absence is
    fine). Each part that is carried must be a regular file, never a symlink; nothing else is copied.
    Every failure here happens strictly after the build, so it is the submission's doing (fail:checker, code 2),
    never infrastructure: a hostile build can fill the tmpfs or leave something that races this copy."""
    src, dst = f"/work/proj/{OLEAN_DIR}/{rel}", f"/work/check/{OLEAN_DIR}/{rel}"
    out = (f"  [ -f {src}.olean ] && [ ! -L {src}.olean ] || return 2\n"
           f"  mkdir -p {dst.rsplit('/', 1)[0]} && cp {src}.olean {dst}.olean || return 2\n")
    for ext in OLEAN_PARTS[1:]:
        s, d = src + ext, dst + ext
        out += (f"  if [ -e {s} ] || [ -L {s} ]; then\n"
                f"    [ -f {s} ] && [ ! -L {s} ] || return 2\n"
                f"    cp {s} {d} || return 2\n"
                f"  fi\n")
    return out

DEPS_EXECUTABLES = ("/deps/toolchain/bin/lake", "/deps/toolchain/bin/lean", "/deps/lean4checker", "/deps/kogaion_check")

def _deps_check() -> str:
    tests = " && ".join([f"[ -f {e} ] && [ -x {e} ]" for e in DEPS_EXECUTABLES] + ["[ -d /deps/packages ]"])
    return (f'{{ {tests}; }} || {{ echo "sandbox setup failed: /deps is incomplete (toolchain lake/lean, lean4checker, '
            f'kogaion_check or packages missing)"; exit 70; }}')

def checker_argv(tag: str, theorems: list[str]) -> str:
    """The checker's arguments as shell words: the umbrella module, then each validated name in double quotes."""
    _check_tag(tag)
    return " ".join([f"OpenProblems.Sub.{tag}"] + [f'"{t}"' for t in _check_names(theorems)])

def run_script(tag: str, local_modules: set[str], theorems: list[str]) -> str:
    argv = checker_argv(tag, theorems)
    deps_check = _deps_check()
    mod_names = [f"OpenProblems.Sub.{tag}"] + [f"OpenProblems.Sub.{tag}.{m}" for m in _check_modules(local_modules)]
    mods = " ".join(mod_names)
    carry = "".join(_carry_olean(m.replace(".", "/")) for m in mod_names)
    return f"""#!/bin/sh
# Written by the kogaion worker. Runs inside the podman sandbox as uid 65534 with no network, as PID 1.
# No errexit: every step prints its exit marker even when the step fails; a non-zero step ends the script.
# Exit code 70 means the sandbox setup itself failed (infrastructure), never a verdict about the submission.
# Every marker is preceded by printf '\\n' so a step's unterminated output cannot glue onto it.
set -u
export PATH=/deps/toolchain/bin:$PATH
export LD_LIBRARY_PATH=/deps/toolchain/lib/lean
export HOME=/work/home
export GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=safe.directory GIT_CONFIG_VALUE_0='*'
# A missing or incomplete /deps mount is infrastructure (exit 70), never a verdict about the submission.
{deps_check}
mkdir -p /work/home /work/proj || exit 70
cp -r /job/. /work/proj/ || exit 70
cd /work/proj || exit 70
mkdir -p .lake && ln -s /deps/packages .lake/packages || exit 70
# The build elaborates submission code, which can write anywhere under /work and leave processes behind. Nothing it
# left is trusted: fresh_check_dir runs only after every other process is killed, and gives lean4checker and
# kogaion_check a new project holding the worker's pins, the read-only packages, and the submission's module oleans
# (each module's .olean, plus its .olean.server and .olean.private when the module system produced them).
# Every step here runs strictly after the build, so every failure (a missing/symlinked module olean, ENOSPC on the
# tmpfs, a leftover process racing one of these writes) is the submission's doing: fresh_check_dir returns 2 and
# run.sh reports it as fail:checker, never infrastructure (exit 70 is reserved for the pre-build /job and /deps
# checks above).
fresh_check_dir() {{
  chmod -R u+rwx /work/check 2>/dev/null; rm -rf /work/check && mkdir /work/check /work/check/.home /work/check/.lake || return 2
  cp /job/lakefile.toml /job/lake-manifest.json /job/lean-toolchain /work/check/ || return 2
  ln -s /deps/packages /work/check/.lake/packages || return 2
{carry}  cd /work/check || return 2
}}
printf '\\n'
echo "KOGAION_STEP build"
lake build OpenProblems.Sub.{tag} 2>&1
b=$?
printf '\\n'
echo "KOGAION_EXIT build $b"
[ "$b" -eq 0 ] || exit 0
printf '\\n'
echo "KOGAION_STEP checker"
kill -9 -1 2>/dev/null; sleep 1; kill -9 -1 2>/dev/null
fresh_check_dir 2>&1
f=$?
if [ "$f" -eq 0 ]; then
  export HOME=/work/check/.home
  lake env /deps/lean4checker {mods} 2>&1
  c=$?
else
  echo "the fresh /work/check project could not be set up after the build (a missing/symlinked module olean, or a copy/link failure)"
  c=1
fi
printf '\\n'
echo "KOGAION_EXIT checker $c"
[ "$c" -eq 0 ] || exit 0
printf '\\n'
echo "KOGAION_STEP check"
LEAN_ABORT_ON_PANIC=1 lake env /deps/kogaion_check {argv} 2>&1
k=$?
printf '\\n'
echo "KOGAION_EXIT check $k"
exit 0
"""

def _write(path: Path, text: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "x", encoding="utf-8", newline="") as f:   # "x": never overwrite, never follow a pre-existing link
        f.write(text)
    os.chmod(path, 0o644)

def write_job_dir(job_root: Path, tag: str, lean_files: dict[str, str], theorems: list[str], lean_root: Path) -> Path:
    """Create job_root/<tag>/ (refusing an existing one). Everything is validated and rendered before any write.
    `theorems` (validated, unique) only go into run.sh as the checker's argv."""
    _check_tag(tag)
    sources = {}
    for rel, content in lean_files.items():
        if not (rel.startswith("lean/") and rel.endswith(".lean")):
            continue   # only lean/**/*.lean from the payload ever reaches the job dir
        if isinstance(content, bytes):
            try:
                content = content.decode("utf-8")
            except UnicodeDecodeError as e:
                raise PayloadError(f"{rel}: not UTF-8: {e}")
        sources[rel] = content
    if not sources:
        raise PayloadError("payload has no lean/**/*.lean files")
    modules = {rel: module_of(rel) for rel in sources}
    local = set(modules.values())
    rendered = {pin: (lean_root / pin).read_text(encoding="utf-8") for pin in PIN_FILES}
    for rel, mod in modules.items():
        rendered["OpenProblems/Sub/" + tag + "/" + mod.replace(".", "/") + ".lean"] = rewrite_imports(sources[rel], tag, local)
    rendered[f"OpenProblems/Sub/{tag}.lean"] = umbrella(tag, local)
    rendered["run.sh"] = run_script(tag, local, theorems)

    job_root = Path(job_root)
    job_root.mkdir(parents=True, exist_ok=True)
    d = job_root / tag
    d.mkdir()   # FileExistsError if the tag dir is already there; never reuse or wipe it
    for rel, text in rendered.items():
        _write(d / rel, text)
    for root, dirs, _files in os.walk(d):
        for name in dirs:
            os.chmod(Path(root) / name, 0o755)
    os.chmod(d, 0o755)
    return d
