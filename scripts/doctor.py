#!/usr/bin/env python3
"""Probe which lab tools are installed and write tools/manifest.json.

Usage: doctor.py [--root DIR] [--json]

Exit code is always 0: a missing tool is information for the agents, not an
error. Agents read tools/manifest.json and avoid strategies whose tool is absent.
Keys: python, venv, cadical, kissat, drat_trim, nauty, lean, gap, pdftotext (on
PATH; the §6 verifiers read PDF sources with it), checked_at.
"""
import argparse, datetime, json, os, shutil, subprocess, sys


def find_root(start):
    d = os.path.abspath(start)
    while True:
        if os.path.exists(os.path.join(d, "ORCHESTRATOR.md")):
            return d
        parent = os.path.dirname(d)
        if parent == d:
            sys.exit(f"could not find repo root (no ORCHESTRATOR.md at or above {start})")
        d = parent


def runs(cmd):
    try:
        return subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                              timeout=60, check=False).returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False


def exe(path):
    return os.access(path, os.X_OK) or os.access(path + ".exe", os.X_OK)


def probe(root):
    T = os.path.join(root, "tools")
    venv_py = os.path.join(root, ".venv", "bin", "python")
    if not os.path.exists(venv_py):  # Windows layout
        venv_py = os.path.join(root, ".venv", "Scripts", "python.exe")
    venv_ok = os.path.exists(venv_py) and runs([venv_py, "-c", "import pysat, ortools, sympy, networkx"])
    lean_dir = os.path.join(root, "lean", "OpenProblems")
    lake = os.path.expanduser("~/.elan/bin/lake")
    lean_ok = os.path.exists(lake) and os.path.isdir(os.path.join(lean_dir, ".lake", "packages", "mathlib"))
    return {
        "python": sys.version.split()[0],
        "venv": bool(venv_ok),
        "cadical": exe(os.path.join(T, "cadical", "build", "cadical")),
        "kissat": exe(os.path.join(T, "kissat", "build", "kissat")),
        "drat_trim": exe(os.path.join(T, "drat-trim", "drat-trim")),
        "nauty": exe(os.path.join(T, "nauty2_8_9", "geng")),
        "lean": bool(lean_ok),
        "gap": exe(os.path.join(T, "gap", "gap")),
        "pdftotext": bool(shutil.which("pdftotext")),  # verifiers read PDF sources with it (poppler-utils)
        "checked_at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    ap.add_argument("--json", action="store_true", help="print the manifest as JSON instead of a table")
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
    for k in ["venv", "cadical", "kissat", "drat_trim", "nauty", "lean", "gap", "pdftotext"]:
        print(f"{k:<10} {'OK' if m[k] else 'missing'}")
    print(f"\npython {m['python']}; manifest written to tools/manifest.json")
    if [k for k in ["venv", "cadical", "kissat", "drat_trim", "nauty"] if not m[k]]:
        print("core tier incomplete: run ./setup.sh")
    if not m["lean"]:
        print("lean tier absent: ./setup.sh --lean   (formalizer agent will be skipped)")
    if not m["gap"]:
        print("gap tier absent:  ./setup.sh --gap    (group-theory computations limited)")
    if not m["pdftotext"]:
        print("pdftotext absent: install poppler-utils (verifiers return CANNOT_VERIFY on PDF-only sources without it)")


if __name__ == "__main__":
    main()
