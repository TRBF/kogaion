import json, pathlib, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
LINT = ROOT / "scripts" / "lint_ledger.py"


def test_real_ledger_is_clean():
    r = subprocess.run([sys.executable, str(LINT)], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout


def test_status_above_evidence_is_rejected(tmp_path):
    (tmp_path / "ORCHESTRATOR.md").write_text("x")
    (tmp_path / "problems" / "toy").mkdir(parents=True)
    (tmp_path / "problems" / "toy" / "statement.md").write_text("s")
    (tmp_path / "ledger.jsonl").write_text(json.dumps({"slug": "toy", "status": "SOLVED_FORMAL", "t": "2026-01-01"}) + "\n")
    r = subprocess.run([sys.executable, str(LINT), str(tmp_path)], capture_output=True, text=True)
    assert r.returncode == 1
    assert "verification" in r.stdout and "writeup.tex" in r.stdout and "result_summary" in r.stdout
