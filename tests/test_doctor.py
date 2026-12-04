import json, pathlib, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
DOCTOR = ROOT / "scripts" / "doctor.py"
KEYS = ["python", "venv", "cadical", "kissat", "drat_trim", "nauty", "lean", "gap", "pdftotext", "checked_at"]


def test_doctor_writes_manifest_in_empty_root(tmp_path):
    (tmp_path / "ORCHESTRATOR.md").write_text("x")
    r = subprocess.run([sys.executable, str(DOCTOR), "--root", str(tmp_path), "--json"],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    out = json.loads(r.stdout)
    m = json.loads((tmp_path / "tools" / "manifest.json").read_text())
    assert out == m
    for k in KEYS:
        assert k in m
    assert m["venv"] is False and m["cadical"] is False and m["lean"] is False
    assert isinstance(m["pdftotext"], bool)


def test_doctor_matches_filesystem():
    """The manifest must agree with what is actually on disk (CI has nothing built; a dev box has everything)."""
    import os
    r = subprocess.run([sys.executable, str(DOCTOR), "--root", str(ROOT), "--json"],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    m = json.loads(r.stdout)
    cadical = ROOT / "tools" / "cadical" / "build" / "cadical"
    assert m["cadical"] == (os.access(cadical, os.X_OK) or os.access(str(cadical) + ".exe", os.X_OK))
    venv = (ROOT / ".venv" / "bin" / "python").exists() or (ROOT / ".venv" / "Scripts" / "python.exe").exists()
    if not venv:
        assert m["venv"] is False
    # Verifiers read PDF sources with pdftotext (ORCHESTRATOR §6, verifier-* agents); the key is a bool
    # agreeing with PATH so a missing binary surfaces in setup.sh --check instead of as CANNOT_VERIFY.
    import shutil
    assert m["pdftotext"] == bool(shutil.which("pdftotext"))


def test_doctor_table_mode_lists_tools():
    r = subprocess.run([sys.executable, str(DOCTOR), "--root", str(ROOT)], capture_output=True, text=True)
    assert r.returncode == 0
    assert "cadical" in r.stdout and "pdftotext" in r.stdout and "manifest written" in r.stdout
