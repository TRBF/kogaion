import json, pathlib, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
DOCTOR = ROOT / "scripts" / "doctor.py"
KEYS = ["python", "venv", "cadical", "kissat", "drat_trim", "nauty", "lean", "gap", "checked_at"]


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


def test_doctor_detects_real_repo_tools():
    r = subprocess.run([sys.executable, str(DOCTOR), "--root", str(ROOT), "--json"],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    m = json.loads(r.stdout)
    assert m["venv"] is True
    assert m["cadical"] is True  # tools/cadical/build/cadical is built in this repo


def test_doctor_table_mode_lists_tools():
    r = subprocess.run([sys.executable, str(DOCTOR), "--root", str(ROOT)], capture_output=True, text=True)
    assert r.returncode == 0
    assert "cadical" in r.stdout and "manifest written" in r.stdout
