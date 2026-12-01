"""Builds the per-job Lean project: worker-owned pins, the submission's modules under OpenProblems.Sub.<tag>.*,
a worker-written Check file, and the sandbox run script. Standard library only.

Security notes.
- Only `lean/**/*.lean` entries of the payload are used; everything else (including any lakefile, manifest or
  toolchain file the payload carries) is ignored. `lakefile.toml`, `lake-manifest.json`, `lean-toolchain` are copied
  from the worker's pinned checkout (`lean_root`). Its `[[lean_lib]] OpenProblems` has the default root
  `OpenProblems`, so every `OpenProblems.Sub.<tag>.*` module belongs to that lib without any lakefile change.
- Imports are rewritten only in the Lean header (the leading run of `import` commands after whitespace and
  comments), mirroring how Lean itself parses a header. Each imported name must be a payload module (rewritten to
  `OpenProblems.Sub.<tag>.<M>`) or start with an external root (kept); anything else is a RewriteError. Header forms
  this parser does not model (`module`, `prelude`, `public/meta/private import`, `import all`, «» names, block
  comments on an import line) fail closed.
- Every name written into the Check file or run script is validated against a strict ASCII regex first, so no
  escaping is needed and Unicode homoglyphs cannot reach the Check file."""
import os, re, uuid
from pathlib import Path
from .extractor import PayloadError

EXTERNAL_ROOTS = {"Mathlib", "Lean", "Init", "Std", "Batteries", "Aesop", "Qq", "ProofWidgets", "Plausible", "LeanSearchClient", "ImportGraph", "Cli"}
MODULE_SEGMENT = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")                       # file/dir names -> module segments
IDENT = r"[A-Za-z_][A-Za-z0-9_']*"
DOTTED_NAME = re.compile(rf"{IDENT}(?:\.{IDENT})*")                          # theorem and import names, ASCII only
TAG = re.compile(r"S[0-9a-f]+")
PIN_FILES = ("lakefile.toml", "lake-manifest.json", "lean-toolchain")
_IMPORT_KW = re.compile(r"import(?![A-Za-z0-9_'.!?])")
_UNSUPPORTED_HEADER = re.compile(r"(?:module|prelude)(?![A-Za-z0-9_'.!?])|(?:(?:public|private|meta)\s+)+import(?![A-Za-z0-9_'.!?])")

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
    if not DOTTED_NAME.fullmatch(name):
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

def rewrite_imports(src: str, tag: str, local_modules: set[str]) -> str:
    _check_tag(tag)
    out, i = [], 0
    while True:
        j = _skip_ws_and_comments(src, i)
        out.append(src[i:j])
        if not _IMPORT_KW.match(src, j):
            if _UNSUPPORTED_HEADER.match(src, j):
                raise RewriteError(f"unsupported Lean header form at offset {j}: {src[j:j + 40]!r}")
            out.append(src[j:])
            return "".join(out)
        end = src.find("\n", j)
        end = len(src) if end < 0 else end
        line = src[j:end]
        body = line[len("import"):]
        if "--" in body:
            body = body[:body.index("--")]
        if "/-" in body or "-/" in body:
            raise RewriteError(f"block comment on an import line: {line!r}")
        names = body.split()
        if not names:
            raise RewriteError(f"empty import: {line!r}")
        out.append("\n".join(f"import {resolve_import(n, tag, local_modules) or n}" for n in names))
        i = end

def _check_names(theorems: list[str]) -> list[str]:
    if not theorems:
        raise PayloadError("manifest lists no theorem names")
    for t in theorems:
        if not isinstance(t, str) or not DOTTED_NAME.fullmatch(t):
            raise PayloadError(f"theorem name is not a dotted ASCII identifier: {t!r}")
    return theorems

def check_file(tag: str, theorems: list[str]) -> str:
    _check_tag(tag)
    parts = [f"import OpenProblems.Sub.{tag}", ""]
    for t in _check_names(theorems):
        parts += [f"#check @{t}", f"#print axioms {t}", ""]
    return "\n".join(parts)

def _check_modules(local_modules: set[str]) -> list[str]:
    for m in local_modules:
        if not all(MODULE_SEGMENT.fullmatch(s) for s in m.split(".")):
            raise PayloadError(f"bad module name {m!r}")
    return sorted(local_modules)

def umbrella(tag: str, local_modules: set[str]) -> str:
    _check_tag(tag)
    return "".join(f"import OpenProblems.Sub.{tag}.{m}\n" for m in _check_modules(local_modules))

def run_script(tag: str, local_modules: set[str]) -> str:
    _check_tag(tag)
    mods = " ".join([f"OpenProblems.Sub.{tag}"] + [f"OpenProblems.Sub.{tag}.{m}" for m in _check_modules(local_modules)])
    return f"""#!/bin/sh
# Written by the kogaion worker. Runs inside the podman sandbox as uid 65534 with no network.
# No errexit: every step prints its exit marker even when the step fails; a non-zero step ends the script.
set -u
export PATH=/deps/toolchain/bin:$PATH
export LD_LIBRARY_PATH=/deps/toolchain/lib/lean
export HOME=/work/home
mkdir -p /work/home /work/proj || exit 70
cp -r /job/. /work/proj/ || exit 70
cd /work/proj || exit 70
mkdir -p .lake && ln -s /deps/packages .lake/packages || exit 70
echo "KOGAION_STEP build"
lake build OpenProblems.Sub.{tag} 2>&1
b=$?
echo "KOGAION_EXIT build $b"
[ "$b" -eq 0 ] || exit 0
echo "KOGAION_STEP checker"
lake env /deps/lean4checker {mods} 2>&1
c=$?
echo "KOGAION_EXIT checker $c"
[ "$c" -eq 0 ] || exit 0
echo "KOGAION_STEP check"
lake env lean Check{tag}.lean 2>&1
k=$?
echo "KOGAION_EXIT check $k"
exit 0
"""

def _write(path: Path, text: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "x", encoding="utf-8", newline="") as f:   # "x": never overwrite, never follow a pre-existing link
        f.write(text)
    os.chmod(path, 0o644)

def write_job_dir(job_root: Path, tag: str, lean_files: dict[str, str], theorems: list[str], lean_root: Path) -> Path:
    """Create job_root/<tag>/ (refusing an existing one). Everything is validated and rendered before any write."""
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
    rendered[f"Check{tag}.lean"] = check_file(tag, theorems)
    rendered["run.sh"] = run_script(tag, local)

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
