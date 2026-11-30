# Deployable Research Lab Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Make this repo a Claude Code research lab anyone can clone, set up with `./setup.sh`, and run via `/hunt` or `/attack`.

**Architecture:** The existing methodology (`ORCHESTRATOR.md`, six agents in `.claude/agents/`, `scripts/ledger.py`) stays the operational source of truth. We add a thin public layer around it: a tiered installer that writes a tool manifest, a problem scaffolder, two project skills that point into the orchestrator, human-facing docs, and a history rewrite to make clones small.

**Tech Stack:** Bash (setup), Python 3.12+ stdlib (scripts, pytest for tests), Claude Code project skills/agents (Markdown with YAML frontmatter), git-filter-repo.

## Global Constraints

- Spec: `docs/superpowers/specs/2026-11-30-deployable-lab-design.md`.
- Never change the mathematics, `ledger.jsonl` records, or `problems/` contents (other than adding nothing). `STATUS.md` may be regenerated only by `scripts/ledger.py status`.
- Python floor 3.12. All scripts run with `.venv/bin/python`; stdlib only for `scripts/`.
- No absolute machine paths anywhere under `.claude/`, `scripts/`, `tools/*.md`, `tools/*.sh`, `ORCHESTRATOR.md`, `docs/`, `README.md`, `CLAUDE.md`. Repo root is "the directory containing `ORCHESTRATOR.md`".
- Compute artifacts over 5 MB are never committed.
- Status labels are exactly the set in `scripts/ledger.py` `ORDER`.
- Commit after every task with the trailer `Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>`.
- Tests live in `tests/`, run with `.venv/bin/python -m pytest tests -q`.

## File map

| path | responsibility |
|---|---|
| `requirements.txt` | pinned Python deps (new) |
| `scripts/doctor.py` | probe tools, print table, write `tools/manifest.json` (new) |
| `scripts/new_problem.py` | scaffold `problems/<slug>/` + ledger CANDIDATE (new) |
| `scripts/ledger.py` | existing; add `scoreboard` subcommand and README marker update |
| `setup.sh` | tiered installer; `--check` delegates to doctor (new) |
| `tests/test_doctor.py`, `tests/test_new_problem.py`, `tests/test_ledger_scoreboard.py` | pytest (new) |
| `.claude/agents/computer.md`, `formalizer.md` | relative paths, manifest awareness (edit) |
| `tools/gap_install.md` | relative path (edit) |
| `.claude/skills/hunt/SKILL.md`, `.claude/skills/attack/SKILL.md` | entry points (new) |
| `CLAUDE.md` | session rules (new) |
| `docs/METHODOLOGY.md` | human-facing methodology (new) |
| `README.md` | front door (new) |
| `.gitignore` | add `tools/manifest.json`, `tests/__pycache__/`, `.pytest_cache/` |

---

### Task 1: Pinned requirements and pytest harness

**Files:**
- Create: `requirements.txt`
- Create: `tests/__init__.py` (empty)
- Create: `tests/test_smoke.py`
- Modify: `.gitignore`

**Interfaces:**
- Produces: `requirements.txt` used by `setup.sh` (Task 4); pytest available in `.venv`.

- [ ] **Step 1: Write requirements.txt from the current venv, plus pytest**

```
# Core scientific stack used by the `computer` agent. Pinned 2026-11-30.
numpy==2.5.5
scipy==1.18.1
sympy==1.14.0
mpmath==1.3.0
gmpy2==2.3.2
networkx==3.7
pandas==3.1.1
python-sat==1.9.dev25
ortools==9.15.6755
z3-solver==5.4.1.0
highspy==1.16.0
cvxpy==1.9.3
pynauty==2.8.8.1
# dev
pytest==9.0.2
```

(Check the latest pytest 9.x on PyPI if 9.0.2 is not available: `.venv/bin/pip index versions pytest`.)

- [ ] **Step 2: Install pytest and verify the pins resolve**

Run: `.venv/bin/pip install -r requirements.txt 2>&1 | tail -2`
Expected: last line contains `Successfully installed pytest-...` or `Requirement already satisfied`, no errors.

- [ ] **Step 3: Write a smoke test**

`tests/test_smoke.py`:
```python
import subprocess, sys, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]

def test_ledger_loads():
    sys.path.insert(0, str(ROOT / "scripts"))
    import ledger
    recs = ledger.load()
    assert "lattice-sensitivity-zd-colorings" in recs
    assert recs["lattice-sensitivity-zd-colorings"]["status"] == "SOLVED_FORMAL"

def test_no_absolute_machine_paths():
    bad = []
    for sub in [".claude", "scripts", "docs", "tools"]:
        for p in (ROOT / sub).rglob("*"):
            if p.suffix in {".md", ".py", ".sh"} and p.is_file() and ".lake" not in p.parts and "gap" != p.parts[-2]:
                txt = p.read_text(errors="ignore")
                if "/data/code/" in txt or "/home/trbf" in txt:
                    bad.append(str(p.relative_to(ROOT)))
    for name in ["ORCHESTRATOR.md", "README.md", "CLAUDE.md"]:
        p = ROOT / name
        if p.exists() and ("/data/code/" in p.read_text() or "/home/trbf" in p.read_text()):
            bad.append(name)
    assert bad == [], f"absolute paths in: {bad}"
```

- [ ] **Step 4: Run tests; expect the path test to FAIL (agents still have absolute paths)**

Run: `.venv/bin/python -m pytest tests -q`
Expected: `1 passed, 1 failed`; failure lists `.claude/agents/computer.md`, `.claude/agents/formalizer.md`, `tools/gap_install.md`.

- [ ] **Step 5: Add ignores and commit (the failing test is fixed in Task 5)**

Append to `.gitignore`:
```
tools/manifest.json
.pytest_cache/
tests/__pycache__/
```

```bash
git add requirements.txt tests .gitignore
git commit -m "Add pinned requirements and pytest smoke tests

Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>"
```

---

### Task 2: `scripts/doctor.py` — tool probe and manifest

**Files:**
- Create: `scripts/doctor.py`
- Create: `tests/test_doctor.py`

**Interfaces:**
- Produces: `python scripts/doctor.py [--json] [--root DIR]` prints a table (or JSON) and writes `<root>/tools/manifest.json` with keys `python`, `venv`, `cadical`, `kissat`, `drat_trim`, `nauty`, `lean`, `gap`, `checked_at`. Exit code 0 always (missing tools are information, not errors).
- Consumed by: `setup.sh --check` (Task 4), agents (Task 5).

- [ ] **Step 1: Write the failing test**

`tests/test_doctor.py`:
```python
import json, subprocess, sys, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
DOCTOR = ROOT / "scripts" / "doctor.py"

def test_doctor_writes_manifest_in_empty_root(tmp_path):
    (tmp_path / "ORCHESTRATOR.md").write_text("x")
    r = subprocess.run([sys.executable, str(DOCTOR), "--root", str(tmp_path), "--json"],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    out = json.loads(r.stdout)
    m = json.loads((tmp_path / "tools" / "manifest.json").read_text())
    assert out == m
    for k in ["python", "venv", "cadical", "kissat", "drat_trim", "nauty", "lean", "gap", "checked_at"]:
        assert k in m
    assert m["venv"] is False and m["cadical"] is False and m["lean"] is False

def test_doctor_detects_real_repo_tools():
    r = subprocess.run([sys.executable, str(DOCTOR), "--root", str(ROOT), "--json"],
                       capture_output=True, text=True)
    m = json.loads(r.stdout)
    assert m["venv"] is True
    assert m["cadical"] is True   # tools/cadical/build/cadical exists in this repo
```

- [ ] **Step 2: Run to verify it fails**

Run: `.venv/bin/python -m pytest tests/test_doctor.py -q`
Expected: FAIL, `No such file or directory: .../scripts/doctor.py`.

- [ ] **Step 3: Implement doctor.py**

```python
#!/usr/bin/env python3
"""Probe which lab tools are installed and write tools/manifest.json.

Usage: doctor.py [--root DIR] [--json]
Exit code is always 0; a missing tool is information for the agents, not an error.
Agents read tools/manifest.json and avoid strategies whose tool is absent.
"""
import argparse, datetime, json, os, shutil, subprocess, sys

def find_root(start):
    d = os.path.abspath(start)
    while True:
        if os.path.exists(os.path.join(d, "ORCHESTRATOR.md")):
            return d
        parent = os.path.dirname(d)
        if parent == d:
            sys.exit("could not find repo root (no ORCHESTRATOR.md above %s)" % start)
        d = parent

def runs(cmd, cwd=None):
    try:
        subprocess.run(cmd, cwd=cwd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=60, check=False)
        return True
    except (OSError, subprocess.TimeoutExpired):
        return False

def probe(root):
    T = os.path.join(root, "tools")
    venv_py = os.path.join(root, ".venv", "bin", "python")
    venv_ok = os.path.exists(venv_py) and runs([venv_py, "-c", "import pysat, ortools, sympy, networkx"])
    lean_dir = os.path.join(root, "lean", "OpenProblems")
    lake = os.path.expanduser("~/.elan/bin/lake")
    lean_ok = os.path.exists(lake) and os.path.isdir(os.path.join(lean_dir, ".lake", "packages", "mathlib"))
    gap = os.path.join(T, "gap", "gap")
    return {
        "python": sys.version.split()[0],
        "venv": bool(venv_ok),
        "cadical": os.access(os.path.join(T, "cadical", "build", "cadical"), os.X_OK),
        "kissat": os.access(os.path.join(T, "kissat", "build", "kissat"), os.X_OK),
        "drat_trim": os.access(os.path.join(T, "drat-trim", "drat-trim"), os.X_OK),
        "nauty": os.access(os.path.join(T, "nauty2_8_9", "geng"), os.X_OK),
        "lean": bool(lean_ok),
        "gap": os.access(gap, os.X_OK),
        "checked_at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
    }

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    root = find_root(a.root)
    m = probe(root)
    os.makedirs(os.path.join(root, "tools"), exist_ok=True)
    with open(os.path.join(root, "tools", "manifest.json"), "w") as f:
        json.dump(m, f, indent=1)
        f.write("\n")
    if a.json:
        print(json.dumps(m, indent=1))
        return
    print(f"{'tool':<10} status")
    for k in ["venv", "cadical", "kissat", "drat_trim", "nauty", "lean", "gap"]:
        print(f"{k:<10} {'OK' if m[k] else 'missing'}")
    print(f"\npython {m['python']}; manifest written to tools/manifest.json")
    missing = [k for k in ["venv", "cadical", "kissat", "drat_trim", "nauty"] if not m[k]]
    if missing:
        print("core tier incomplete: run ./setup.sh")
    if not m["lean"]:
        print("lean tier absent: ./setup.sh --lean   (formalizer agent will be skipped)")
    if not m["gap"]:
        print("gap tier absent:  ./setup.sh --gap    (group-theory computations limited)")

if __name__ == "__main__":
    main()
```

- [ ] **Step 4: Run tests**

Run: `chmod +x scripts/doctor.py && .venv/bin/python -m pytest tests/test_doctor.py -q`
Expected: `2 passed`.

- [ ] **Step 5: Commit**

```bash
git add scripts/doctor.py tests/test_doctor.py
git commit -m "Add scripts/doctor.py: probe tools, write tools/manifest.json

Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>"
```

---

### Task 3: `scripts/new_problem.py` — problem scaffolder

**Files:**
- Create: `scripts/new_problem.py`
- Create: `tests/test_new_problem.py`

**Interfaces:**
- Produces: `new_problem.py <slug> --title T --source S (--statement "..." | --statement-file F) [--N n] [--T t] [--root DIR]`. Creates `problems/<slug>/{statement.md,attempts/,compute/}`, appends a CANDIDATE record via `ledger.upsert`, regenerates STATUS.md. Exit 2 and no changes if `problems/<slug>` exists.
- Consumes: `ledger.load`, `ledger.upsert`, `ledger.status` from `scripts/ledger.py`. Note: `ledger.py` hardcodes `ROOT` from its own location; for `--root` we set `ledger.LEDGER` and `ledger.STATUS` before calling.
- Consumed by: `/attack` skill (Task 6).

- [ ] **Step 1: Write the failing test**

`tests/test_new_problem.py`:
```python
import json, subprocess, sys, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
NP = ROOT / "scripts" / "new_problem.py"

def run(args, root):
    return subprocess.run([sys.executable, str(NP), *args, "--root", str(root)], capture_output=True, text=True)

def test_scaffold_and_refuse_overwrite(tmp_path):
    (tmp_path / "ORCHESTRATOR.md").write_text("x")
    r = run(["toy-sum-of-two-squares", "--title", "Toy", "--source", "user, 2026-11-30",
             "--statement", "Every prime p = 1 mod 4 is a sum of two squares.", "--N", "1", "--T", "0.9"], tmp_path)
    assert r.returncode == 0, r.stderr
    d = tmp_path / "problems" / "toy-sum-of-two-squares"
    assert (d / "statement.md").exists() and (d / "attempts").is_dir() and (d / "compute").is_dir()
    txt = (d / "statement.md").read_text()
    assert "sum of two squares" in txt and "user, 2026-11-30" in txt
    rec = json.loads((tmp_path / "ledger.jsonl").read_text().strip().splitlines()[-1])
    assert rec["slug"] == "toy-sum-of-two-squares" and rec["status"] == "CANDIDATE" and rec["N"] == 1 and rec["T"] == 0.9
    assert (tmp_path / "STATUS.md").exists()
    r2 = run(["toy-sum-of-two-squares", "--title", "Toy", "--source", "s", "--statement", "x"], tmp_path)
    assert r2.returncode == 2 and "exists" in r2.stderr

def test_bad_slug_rejected(tmp_path):
    (tmp_path / "ORCHESTRATOR.md").write_text("x")
    r = run(["Not A Slug", "--title", "T", "--source", "s", "--statement", "x"], tmp_path)
    assert r.returncode == 2
```

- [ ] **Step 2: Run to verify it fails**

Run: `.venv/bin/python -m pytest tests/test_new_problem.py -q`
Expected: FAIL, script not found.

- [ ] **Step 3: Implement**

```python
#!/usr/bin/env python3
"""Scaffold problems/<slug>/ for a user-supplied problem and register it as CANDIDATE.

Usage:
  new_problem.py <slug> --title T --source S (--statement "..." | --statement-file F)
                 [--N n] [--T t] [--root DIR]
Refuses (exit 2) if problems/<slug> already exists or slug is not kebab-case.
"""
import argparse, datetime, os, re, sys

TEMPLATE = """# {slug}

**Slug:** `{slug}`  
**Source:** {source}  
**Source type:** user-supplied via /attack  
**Recorded:** {date}

## Exact statement (verbatim from source)

{statement}

## Notability evidence
(to be filled by lit-checker)

## Known partial results
(none recorded yet; lit-checker fills this in)

## Last known status
Unknown at intake; see lit_check.md.

## Tractability notes
(orchestrator fills in after lit-check)

## Scores (orchestrator, initial)
N = {N}, T = {T}
"""

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("slug")
    ap.add_argument("--title", required=True)
    ap.add_argument("--source", required=True)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--statement")
    g.add_argument("--statement-file")
    ap.add_argument("--N", type=int, default=2)
    ap.add_argument("--T", type=float, default=0.1)
    ap.add_argument("--root", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    a = ap.parse_args()

    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", a.slug):
        sys.exit("slug must be kebab-case: lowercase letters, digits, single hyphens")
    root = os.path.abspath(a.root)
    pdir = os.path.join(root, "problems", a.slug)
    if os.path.exists(pdir):
        sys.exit(f"problems/{a.slug} already exists; choose another slug or edit it by hand")

    statement = a.statement if a.statement is not None else open(a.statement_file).read().strip()
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import ledger
    ledger.ROOT = root
    ledger.LEDGER = os.path.join(root, "ledger.jsonl")
    ledger.STATUS = os.path.join(root, "STATUS.md")

    os.makedirs(os.path.join(pdir, "attempts"))
    os.makedirs(os.path.join(pdir, "compute"))
    with open(os.path.join(pdir, "statement.md"), "w") as f:
        f.write(TEMPLATE.format(slug=a.slug, source=a.source, statement=statement, N=a.N, T=a.T,
                                date=datetime.date.today().isoformat()))
    ledger.upsert({"slug": a.slug, "title": a.title, "source_short": a.source[:60], "source": a.source,
                   "status": "CANDIDATE", "N": a.N, "T": a.T,
                   "note": "intake via new_problem.py (/attack); lit-check pending"})
    ledger.status()
    print(f"created problems/{a.slug}/statement.md and ledger CANDIDATE record")

if __name__ == "__main__":
    main()
```

- [ ] **Step 4: Run tests**

Run: `chmod +x scripts/new_problem.py && .venv/bin/python -m pytest tests/test_new_problem.py -q`
Expected: `2 passed`. Then confirm the real repo was not touched: `git status --short | grep -c problems` prints `0`.

- [ ] **Step 5: Commit**

```bash
git add scripts/new_problem.py tests/test_new_problem.py
git commit -m "Add scripts/new_problem.py: scaffold a user-supplied problem

Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>"
```

---

### Task 4: `setup.sh` — tiered installer

**Files:**
- Create: `setup.sh` (executable)

**Interfaces:**
- Produces: `./setup.sh [--lean] [--gap] [--all] [--check] [--dry-run]`. No flags = core tier. Always ends by running `scripts/doctor.py`.
- Consumes: `requirements.txt` (Task 1), `scripts/doctor.py` (Task 2), `tools/gap_install.md` for GAP details.

- [ ] **Step 1: Write setup.sh**

```bash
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

CORE=1; LEAN=0; GAP=0; CHECK_ONLY=0; DRY=0
for a in "$@"; do case "$a" in
  --lean) LEAN=1;; --gap) GAP=1;; --all) LEAN=1; GAP=1;;
  --check) CHECK_ONLY=1;; --dry-run) DRY=1;;
  -h|--help) sed -n '2,9p' "$0"; exit 0;;
  *) echo "unknown flag $a"; exit 1;;
esac; done

run() { if [ "$DRY" = 1 ]; then echo "+ $*"; else echo "+ $*"; "$@"; fi; }
have() { command -v "$1" >/dev/null 2>&1; }
need() { for c in "$@"; do have "$c" || { echo "missing system tool: $c (install via your package manager)"; exit 1; }; done; }
PY="${PYTHON:-python3}"
JOBS="$(nproc 2>/dev/null || sysctl -n hw.ncpu 2>/dev/null || echo 4)"

core() {
  need git gcc make "$PY"
  "$PY" -c 'import sys; assert sys.version_info >= (3,12), "Python >= 3.12 required"'
  if [ ! -x .venv/bin/python ]; then run "$PY" -m venv .venv; fi
  run .venv/bin/pip install -q -r requirements.txt
  mkdir -p tools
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
    (cd tools/drat-trim && run make)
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
  (cd lean/OpenProblems && run lake exe cache get && run lake build)
}

gap() {
  # Mirrors tools/gap_install.md. GAP 4.16.1 core+packages tarball.
  need curl tar make gcc
  if [ ! -x tools/gap/gap ]; then
    local url="https://github.com/gap-system/gap/releases/download/v4.16.1/gap-4.16.1.tar.gz"
    [ -f tools/gap-4.16.1.tar.gz ] || run curl -fL -o tools/gap-4.16.1.tar.gz "$url"
    run tar -xzf tools/gap-4.16.1.tar.gz -C tools
    run mv tools/gap-4.16.1 tools/gap
    (cd tools/gap && run ./configure && run make -j"$JOBS")
    (cd tools/gap/pkg && MAKEFLAGS=-j"$JOBS" run ../bin/BuildPackages.sh)
    rm -f tools/gap-4.16.1.tar.gz
  fi
}

if [ "$CHECK_ONLY" = 0 ]; then
  [ "$CORE" = 1 ] && core
  [ "$LEAN" = 1 ] && lean
  [ "$GAP" = 1 ] && gap
fi
echo; "${ROOT}/.venv/bin/python" scripts/doctor.py 2>/dev/null || "$PY" scripts/doctor.py
```

- [ ] **Step 2: Dry-run every tier and check it prints only commands**

Run: `chmod +x setup.sh && ./setup.sh --dry-run --all 2>&1 | head -30`
Expected: lines starting with `+ ` for pip install, and (since cadical, kissat, drat-trim, nauty exist) no build lines for them; lean section prints `+ lake exe cache get`, `+ lake build`; gap section prints nothing (already installed); then the doctor table.

- [ ] **Step 3: Real core run on this machine (should be a no-op apart from pip)**

Run: `./setup.sh 2>&1 | tail -12`
Expected: doctor table with `venv OK`, `cadical OK`, `kissat OK`, `drat_trim OK`, `nauty OK`, `lean OK`, `gap OK`.

- [ ] **Step 4: Check mode**

Run: `./setup.sh --check | head -3`
Expected: table header and `venv OK`.

- [ ] **Step 5: Commit**

```bash
git add setup.sh
git commit -m "Add setup.sh: tiered installer (core / --lean / --gap) with --check and --dry-run

Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>"
```

---

### Task 5: Portability edits to agents and tool docs

**Files:**
- Modify: `.claude/agents/computer.md:15-16`
- Modify: `.claude/agents/formalizer.md:10`
- Modify: `tools/gap_install.md:6`
- Modify: `ORCHESTRATOR.md:51` area (§1 step 3) — mention manifest.

**Interfaces:**
- Consumes: `tools/manifest.json` keys from Task 2.

- [ ] **Step 1: Edit computer.md**

Replace the line beginning `- Use the repo's Python: ` with:

```
- Use the repo's Python at `.venv/bin/python` relative to the repo root (the directory containing `ORCHESTRATOR.md`). Install extra packages with `.venv/bin/pip` if needed (be frugal).
- Before choosing a method, read `tools/manifest.json` (written by `scripts/doctor.py`). Keys `cadical`, `kissat`, `drat_trim`, `nauty`, `gap` tell you which external tools exist under `tools/`. If a tool you need is `false`, say so in your report and use an available alternative (e.g. pysat's bundled solvers instead of kissat, networkx enumeration instead of geng for tiny cases); never silently shrink the computation.
- Binaries, when present: `tools/cadical/build/cadical`, `tools/kissat/build/kissat`, `tools/drat-trim/drat-trim`, `tools/nauty2_8_9/geng`, `tools/gap.sh`.
```

Also replace `- Machine: 16 cores, ~7 GB RAM. Don't exceed ~4 GB RAM` with `- Check the machine (`nproc`, `free -g`) and stay under roughly half of RAM`.

- [ ] **Step 2: Edit formalizer.md**

Replace the `Environment:` paragraph's first sentence with:

```
Environment: Lean project at `lean/OpenProblems` relative to the repo root (the directory containing `ORCHESTRATOR.md`), with Mathlib. First read `tools/manifest.json`: if `"lean": false`, stop immediately and report "Lean tier not installed; run ./setup.sh --lean" — do not attempt to install it yourself.
```

Keep the rest of the paragraph (PATH export, where to write files, how to find Mathlib names).

- [ ] **Step 3: Edit tools/gap_install.md line 6**

Change `/data/code/conjecturesgobrr/tools/gap/` to `tools/gap/` (repo-relative).

- [ ] **Step 4: Edit ORCHESTRATOR.md §1 step 3**

After the sentence ending `(elan in ~/.elan/bin).` append: ` Run `./setup.sh --check` at session start; `tools/manifest.json` records which tiers exist. Do not dispatch `formalizer` when `lean` is false; tell `computer` which tools are present.`

- [ ] **Step 5: Run the full test suite; the path test now passes**

Run: `.venv/bin/python -m pytest tests -q`
Expected: all passed (smoke 2 + doctor 2 + new_problem 2 = `6 passed`).

- [ ] **Step 6: Commit**

```bash
git add .claude/agents/computer.md .claude/agents/formalizer.md tools/gap_install.md ORCHESTRATOR.md
git commit -m "Agents: repo-relative paths, read tools/manifest.json

Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>"
```

---

### Task 6: `/hunt` and `/attack` skills

**Files:**
- Create: `.claude/skills/hunt/SKILL.md`
- Create: `.claude/skills/attack/SKILL.md`

**Interfaces:**
- Consumes: `scripts/new_problem.py` CLI (Task 3), `scripts/ledger.py`, `scripts/doctor.py`.

- [ ] **Step 1: Write hunt/SKILL.md**

```markdown
---
name: hunt
description: Run the autonomous open-problems research loop (discover, lit-check, prioritize, solve, verify) as described in ORCHESTRATOR.md. Use when the user says /hunt, "start the lab", "keep solving", or "resume the research loop".
---

# /hunt — autonomous research loop

You are now the ORCHESTRATOR. Do these in order, every time:

1. Read `ORCHESTRATOR.md` in full. Its §0 honesty rules override everything else in this session.
2. Run `./setup.sh --check` and read `tools/manifest.json`. Run `.venv/bin/python scripts/ledger.py status` and read `STATUS.md`. If `RESUME.md` exists, read it.
3. If the argument is `resume`, pick up the interrupted work listed in `RESUME.md` first. If the argument names sources (e.g. `erdosproblems`, `kourovka`), restrict the next discovery round to them. No argument: continue the §8 loop from the current ledger.
4. Run the §8 loop. Dispatch subagents by type (`scout`, `lit-checker`, `solver`, `computer`, `verifier`, `formalizer`); never do the mathematics yourself. Respect the §9 budget.
5. After every problem-level event, upsert the ledger via `scripts/ledger.py upsert '<json>'` (this regenerates STATUS.md) and commit with a message naming the slug and the status change.
6. Stop only when the user says stop, or when blocked on something only a human can provide; in that case write the question into the ledger record as `blocked_on_human` and say so.

Never assign a status higher than its verification evidence (ORCHESTRATOR §6). If unsure, `UNVERIFIED`.
```

- [ ] **Step 2: Write attack/SKILL.md**

```markdown
---
name: attack
description: Bring one conjecture or open problem (plain statement, URL, or arXiv reference) and run the lab's lit-check, solve, and verify pipeline on it alone. Use when the user says /attack, "try to prove this", or pastes a conjecture.
---

# /attack <statement | URL | arXiv id[, section]>

Run the lab on exactly one user-supplied problem. Read `ORCHESTRATOR.md` first; §0 (honesty) and §3, §5, §6, §9 apply verbatim. Steps:

1. **Intake.**
   - If the argument is a URL or arXiv id: dispatch a `scout` to fetch it and return the verbatim statement, source citation, and known partial results. Do not paraphrase.
   - If it is plain text: use it verbatim; source is `user, <today's date>`. Ask the user only if a quantifier or definition is genuinely ambiguous; otherwise record your reading explicitly in `statement.md` under "Interpretation".
   - Pick a kebab-case slug (`<author>-<key-terms>`). Run:
     `.venv/bin/python scripts/new_problem.py <slug> --title "<title>" --source "<source>" --statement-file <tmpfile> --N <1-5> --T <0-1>`
2. **Lit-check (§3).** Dispatch `lit-checker` with `problems/<slug>/statement.md`. Write its report to `problems/<slug>/lit_check.md`. If `SOLVED`: upsert status `ALREADY_SOLVED` with the citation, report to the user, stop. If `AMBIGUOUS`: upsert `AMBIGUOUS`, report, stop.
3. **Score (§4)** and upsert `OPEN` with N, T.
4. **Solve (§5)** under the §9 budget: one `computer` plus up to three `solver`s with different strategies, then a fresh critic. Attempts go to `problems/<slug>/attempts/`, code to `compute/`.
5. **Verify (§6)** anything claimed: statement fidelity, novelty re-check, three adversarial `verifier`s, then `formalizer` if `tools/manifest.json` has `"lean": true`. Reports to `problems/<slug>/verification.md`.
6. **Record.** Upsert final status with `result_summary` and `verification_level`. If ≥ PARTIAL, write `problems/<slug>/writeup.tex`. Commit. Tell the user the status and exactly what was and was not verified.

Never report "proved" for anything below `SOLVED_FORMAL`; `SOLVED_INFORMAL` must be presented as "needs expert review".
```

- [ ] **Step 3: Verify Claude Code sees the skills**

Run: `claude --print "List the project skills available in this repo by name only." 2>/dev/null | head -5` (or open `claude` interactively and type `/` to see `hunt` and `attack`).
Expected: `hunt` and `attack` listed.

- [ ] **Step 4: Commit**

```bash
git add .claude/skills
git commit -m "Add /hunt and /attack project skills

Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>"
```

---

### Task 7: `CLAUDE.md` and `docs/METHODOLOGY.md`

**Files:**
- Create: `CLAUDE.md`
- Create: `docs/METHODOLOGY.md`

- [ ] **Step 1: Write CLAUDE.md**

```markdown
# conjecturesgobrr — session rules

This repo is an autonomous mathematics research lab run inside Claude Code.

- On session start read `ORCHESTRATOR.md`, then `.venv/bin/python scripts/ledger.py status` and `STATUS.md`, then `RESUME.md` if present. The ledger is the memory.
- Entry points: `/hunt` (autonomous loop) and `/attack <problem>` (one user-supplied problem). Both delegate to `ORCHESTRATOR.md`.
- Python is `.venv/bin/python`. External tools live under `tools/`; `tools/manifest.json` (from `./setup.sh --check`) says which exist.
- Subagent types: `scout`, `lit-checker`, `solver`, `computer`, `verifier`, `formalizer` in `.claude/agents/`. The orchestrator never does the mathematics itself.
- Honesty rules (ORCHESTRATOR §0) are non-negotiable: a status is never higher than its verification evidence; statement drift and "already known" are the two failure modes to check first.
- Never commit compute artifacts over 5 MB; list them in `.gitignore` and say in `compute/report.md` how to regenerate them.
- `STATUS.md` is generated; edit the ledger, not the file.
- Tests: `.venv/bin/python -m pytest tests -q`.
```

- [ ] **Step 2: Write docs/METHODOLOGY.md**

Write ~150 lines of prose covering, in this order, each as a `##` section: Overview (the loop in one paragraph); Roles (the six agents, one paragraph each: input, output, what they are forbidden to do); Pipeline (ASCII diagram: scout → lit-check → score → [computer ∥ solvers] → critic → claim? → fidelity check → novelty re-check → 3 adversarial verifiers → formalizer → writeup); Status labels (table: label, meaning, minimum evidence, copied from ORCHESTRATOR §6 and `ledger.py` ORDER); Verification levels 6.1–6.4 (what each catches, with the statement-drift and already-known examples); Budget and stall policy (restate §9); Problem directory contract (table of files: `statement.md`, `lit_check.md`, `attempts/`, `compute/` with `report.md`, `lean/`, `verification.md`, `writeup.tex`); What "formal" means here (Lean with `#print axioms` showing only `propext`, `Classical.choice`, `Quot.sound`; or DRAT accepted by drat-trim; or independent reimplementation agreeing on every value); Known failure modes; Reproducing a result (clone, setup, open `problems/<slug>/compute/report.md`, run the recorded command). End with "Operational source of truth: `ORCHESTRATOR.md`."

- [ ] **Step 3: Run the path test**

Run: `.venv/bin/python -m pytest tests/test_smoke.py -q`
Expected: `2 passed`.

- [ ] **Step 4: Commit**

```bash
git add CLAUDE.md docs/METHODOLOGY.md
git commit -m "Add CLAUDE.md session rules and docs/METHODOLOGY.md

Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>"
```

---

### Task 8: Scoreboard subcommand and README

**Files:**
- Modify: `scripts/ledger.py` (add `scoreboard()` and `readme` command)
- Create: `tests/test_ledger_scoreboard.py`
- Create: `README.md`

**Interfaces:**
- Produces: `ledger.py scoreboard` prints a Markdown table of SOLVED_*/PARTIAL records; `ledger.py readme` rewrites the block between `<!-- scoreboard:start -->` and `<!-- scoreboard:end -->` in `README.md`.

- [ ] **Step 1: Write the failing test**

`tests/test_ledger_scoreboard.py`:
```python
import subprocess, sys, pathlib, shutil

ROOT = pathlib.Path(__file__).resolve().parents[1]

def test_scoreboard_lists_results():
    r = subprocess.run([sys.executable, str(ROOT / "scripts" / "ledger.py"), "scoreboard"], capture_output=True, text=True)
    assert r.returncode == 0
    assert "| status | problem |" in r.stdout
    assert "lattice-sensitivity-zd-colorings" in r.stdout
    assert "CANDIDATE" not in r.stdout

def test_readme_markers_updated(tmp_path):
    sys.path.insert(0, str(ROOT / "scripts"))
    import ledger
    readme = tmp_path / "README.md"
    readme.write_text("head\n<!-- scoreboard:start -->\nold\n<!-- scoreboard:end -->\ntail\n")
    ledger.update_readme(str(readme))
    txt = readme.read_text()
    assert "old" not in txt and "lattice-sensitivity-zd-colorings" in txt and txt.startswith("head\n") and txt.endswith("tail\n")
```

- [ ] **Step 2: Run to verify it fails**

Run: `.venv/bin/python -m pytest tests/test_ledger_scoreboard.py -q`
Expected: FAIL (`scoreboard` unknown command → IndexError/KeyError, `update_readme` missing).

- [ ] **Step 3: Add to ledger.py** (before `if __name__=='__main__':`)

```python
def scoreboard():
    recs=load()
    res=[r for r in recs.values() if r.get('status') in ('SOLVED_FORMAL','SOLVED_INFORMAL','PARTIAL')]
    res.sort(key=lambda r:(ORDER.index(r['status']),r['slug']))
    out=["| status | problem | result | verification |","|---|---|---|---|"]
    for r in res:
        summ=r.get('result_summary','').split('. ')[0].rstrip('.')
        ver=r.get('verification_level','none')
        for tag in ('LEAN COMPLETE','FORMAL (certificates)','DRAT'):
            if tag in ver: ver=tag; break
        else: ver=ver.split(';')[0][:60]
        out.append(f"| {r['status']} | [`{r['slug']}`](problems/{r['slug']}/) | {summ[:220]} | {ver} |")
    return '\n'.join(out)

def update_readme(path):
    txt=open(path).read()
    a,b='<!-- scoreboard:start -->','<!-- scoreboard:end -->'
    i,j=txt.index(a)+len(a),txt.index(b)
    open(path,'w').write(txt[:i]+'\n'+scoreboard()+'\n'+txt[j:])
```

and in `__main__`:
```python
    elif cmd=='scoreboard': print(scoreboard())
    elif cmd=='readme': update_readme(os.path.join(ROOT,'README.md')); print('README.md scoreboard updated')
```

- [ ] **Step 4: Run tests**

Run: `.venv/bin/python -m pytest tests/test_ledger_scoreboard.py -q`
Expected: `2 passed`.

- [ ] **Step 5: Write README.md**

Structure (write real prose; the scoreboard block is filled by the script):

```markdown
# conjecturesgobrr

An autonomous mathematics research lab that runs inside Claude Code. It finds genuine open problems, checks they are still open, attacks them with parallel solver and computation agents, and refuses to call anything solved until it survives adversarial review and, where possible, Lean 4 formalization.

> **Every result below is machine-generated and needs review by a human expert before it is announced, cited, or believed.** The lab's job is to make that review cheap: each result ships with its exact source statement, the full attempt history, reproducible code, independent verifier reports, and where marked, a kernel-checked Lean proof or DRAT certificate.

## Honesty rules
(ORCHESTRATOR §0 rules 1–5, verbatim, as a numbered list.)

## Results so far
<!-- scoreboard:start -->
<!-- scoreboard:end -->
Full ledger with queue and failures: [STATUS.md](STATUS.md). Regenerate this table with `.venv/bin/python scripts/ledger.py readme`.

## How it works
(ASCII pipeline diagram; 6 roles, one line each; pointer to docs/METHODOLOGY.md and ORCHESTRATOR.md.)

## Quickstart
```bash
git clone https://github.com/TRBF/conjecturesgobrr && cd conjecturesgobrr
./setup.sh            # core: Python venv + SAT solvers + nauty (~5 min)
./setup.sh --lean     # optional: Lean 4 + Mathlib (~8 GB)
./setup.sh --gap      # optional: GAP 4.16 (~1.7 GB)
claude                # opens Claude Code in the repo
```
Then `/hunt` to run the autonomous loop, or `/attack <statement | URL | arXiv id>` to bring your own problem.

## What it costs
(Agents run on Claude Opus by default (`model:` line in `.claude/agents/*.md` is the knob). A solving round is ≈1.5M subagent tokens per problem (ORCHESTRATOR §9). Hardware: this history was produced on 16 cores / 7 GB RAM; SAT sweeps use `timeout`.)

## Repository layout
(table: ORCHESTRATOR.md, .claude/agents, .claude/skills, scripts/, problems/<slug>/, ledger.jsonl, STATUS.md, discovery/, lean/OpenProblems, tools/, docs/.)

## Reproducing a result
(3 steps pointing at `problems/<slug>/compute/report.md`, `verification.md`, `lean/`.)

## Repo history note
(Filled in Task 10 after the rewrite.)

## Citing / License
MIT. If you use a result, cite the original problem source given in `problems/<slug>/statement.md` and link this repo and the commit.
```

Then run `.venv/bin/python scripts/ledger.py readme` to fill the table.

- [ ] **Step 6: Full test suite and commit**

Run: `.venv/bin/python -m pytest tests -q`
Expected: `8 passed`.

```bash
git add scripts/ledger.py tests/test_ledger_scoreboard.py README.md
git commit -m "Add README front door and ledger scoreboard generator

Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>"
```

---

### Task 9: Fresh-clone verification

**Files:** none created in the repo.

- [ ] **Step 1: Clone into the scratchpad and run core setup**

```bash
S=/data/tmp/claude-1000/-data-code-conjecturesgobrr/4abea660-fb72-4676-9315-7c96451c1bc6/scratchpad
rm -rf "$S/clone" && git clone -q /data/code/conjecturesgobrr "$S/clone" && cd "$S/clone" && ./setup.sh 2>&1 | tail -15
```
Expected: builds cadical, kissat, drat-trim, nauty from source (several minutes); doctor table ends with `venv OK` through `nauty OK`, `lean missing`, `gap missing`.

- [ ] **Step 2: Regenerate STATUS.md and diff**

Run: `cd "$S/clone" && .venv/bin/python scripts/ledger.py status >/dev/null && git diff --stat STATUS.md`
Expected: only the timestamp line changes (1 file, 1 insertion, 1 deletion).

- [ ] **Step 3: Tests pass in the clone**

Run: `cd "$S/clone" && .venv/bin/python -m pytest tests -q`
Expected: `8 passed` (doctor test `test_doctor_detects_real_repo_tools` passes because cadical was just built).

- [ ] **Step 4: Record any fix needed, commit in the main repo, delete the clone**

If a step failed, fix it in `/data/code/conjecturesgobrr`, commit, and repeat from Step 1. Then `rm -rf "$S/clone"`.

---

### Task 10: History rewrite and force-push

**Files:**
- Modify: `README.md` ("Repo history note")

Preconditions: all previous tasks committed and pushed; `git status` clean; second working copy `/home/trbf/c/conjecturesgobrr` has no local changes (`git -C /home/trbf/c/conjecturesgobrr status --short` is empty).

- [ ] **Step 1: Push current main, record old head**

```bash
cd /data/code/conjecturesgobrr && git push origin main && OLD=$(git rev-parse HEAD) && echo $OLD
```

- [ ] **Step 2: Install git-filter-repo and make a mirror**

```bash
.venv/bin/pip install -q git-filter-repo
S=/data/tmp/claude-1000/-data-code-conjecturesgobrr/4abea660-fb72-4676-9315-7c96451c1bc6/scratchpad
rm -rf "$S/mirror" && git clone -q --mirror git@github.com:TRBF/conjecturesgobrr.git "$S/mirror"
```

- [ ] **Step 3: Compute the dead-blob list (blobs > 5 MB not in HEAD)**

```bash
cd "$S/mirror"
git ls-tree -r HEAD --format='%(objectname)' | sort > /tmp_head_blobs.txt 2>/dev/null || git ls-tree -r HEAD | awk '{print $3}' | sort > "$S/head_blobs.txt"
git rev-list --objects --all | git cat-file --batch-check='%(objecttype) %(objectname) %(objectsize)' \
  | awk '$1=="blob" && $3>5242880 {print $2}' | sort > "$S/big_blobs.txt"
comm -23 "$S/big_blobs.txt" "$S/head_blobs.txt" > "$S/dead_big_blobs.txt"
wc -l "$S/dead_big_blobs.txt"
```
Expected: a few dozen ids (the raw `bfout/*.txt`, `.ckpt`, `.cnf.body` files, GAP gifs).

- [ ] **Step 4: Rewrite**

```bash
cd "$S/mirror" && /data/code/conjecturesgobrr/.venv/bin/git-filter-repo --path tools/gap --invert-paths --strip-blobs-with-ids "$S/dead_big_blobs.txt" --force
git count-objects -vH | grep size-pack
```
Expected: `size-pack` well under 400 MiB.

- [ ] **Step 5: Verify HEAD tree is unchanged**

```bash
cd "$S/mirror" && NEW=$(git rev-parse main) && git diff --stat $OLD $NEW 2>/dev/null | tail -1
```
If `$OLD` is unknown in the mirror (rewritten away), compare trees instead: `git -C /data/code/conjecturesgobrr rev-parse HEAD^{tree}` must equal `git -C "$S/mirror" rev-parse main^{tree}`. Expected: identical tree hashes.

- [ ] **Step 6: Force-push and re-point both working copies**

```bash
cd "$S/mirror" && git push --force --mirror origin
cd /data/code/conjecturesgobrr && git fetch origin && git reset --hard origin/main && git reflog expire --expire=now --all && git gc --prune=now --aggressive -q && git count-objects -vH | grep size-pack
cd /home/trbf/c && rm -rf conjecturesgobrr && git clone -q git@github.com:TRBF/conjecturesgobrr.git && du -sh conjecturesgobrr/.git
```
Expected: both under 400 MB. Note: `.venv`, `tools/*`, `lean/.lake` in `/data/code/conjecturesgobrr` are untracked and survive the reset.

- [ ] **Step 7: README history note and final push**

Replace the "Repo history note" placeholder in README.md with:
```
## Repo history note
History was rewritten on 2026-11-30 to remove an accidentally committed GAP install and superseded raw compute outputs (old head `<OLD>`, new head `<NEW>`). Clones made before that date must be re-cloned.
```
```bash
cd /data/code/conjecturesgobrr && .venv/bin/python -m pytest tests -q && git add README.md && git commit -m "README: history rewrite note

Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>" && git push origin main
```

---

## Self-review

- Spec coverage: README (T8), CLAUDE.md (T7), skills (T6), setup tiers + manifest (T4, T2), agent edits (T5), new_problem (T3), METHODOLOGY (T7), history rewrite (T10), testing (T1, T9). All covered.
- Placeholders: README "Repo history note" is intentionally filled in T10 step 7; METHODOLOGY section list is prose instructions with explicit contents.
- Names: `tools/manifest.json` keys consistent across T2, T5, T6; `new_problem.py` flags consistent between T3 and T6; `scoreboard`/`update_readme` consistent in T8.
