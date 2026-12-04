import json, pathlib, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
NP = ROOT / "scripts" / "new_problem.py"


def run(args, root):
    return subprocess.run([sys.executable, str(NP), *args, "--root", str(root)], capture_output=True, text=True)


def test_scaffold_and_refuse_overwrite(tmp_path):
    (tmp_path / "ORCHESTRATOR.md").write_text("x")
    (tmp_path / "site").mkdir()  # a full checkout has the website; export must land here, not in the real repo
    r = run(["toy-sum-of-two-squares", "--title", "Toy", "--source", "user, 2026-11-30",
             "--statement", "Every prime p = 1 mod 4 is a sum of two squares.", "--N", "1", "--T", "0.9"], tmp_path)
    assert r.returncode == 0, r.stderr
    d = tmp_path / "problems" / "toy-sum-of-two-squares"
    assert (d / "statement.md").exists() and (d / "attempts").is_dir() and (d / "compute").is_dir()
    txt = (d / "statement.md").read_text()
    assert "sum of two squares" in txt and "user, 2026-11-30" in txt
    # C-06: every scaffolded statement.md carries the intake-reading section (frozen once IN_PROGRESS)
    assert "## Reading fixed at intake" in txt
    rec = json.loads((tmp_path / "ledger.jsonl").read_text().strip().splitlines()[-1])
    assert rec["slug"] == "toy-sum-of-two-squares"
    assert rec["status"] == "CANDIDATE" and rec["N"] == 1 and rec["T"] == 0.9
    assert (tmp_path / "STATUS.md").exists()
    assert (tmp_path / "site" / "data" / "ledger.json").exists(), "site export must follow --root"
    real = ROOT / "site" / "data" / "ledger.json"  # absent in a sparse install
    if real.exists():
        assert "toy-sum-of-two-squares" not in real.read_text(), "must not touch the real site data"
    r2 = run(["toy-sum-of-two-squares", "--title", "Toy", "--source", "s", "--statement", "x"], tmp_path)
    assert r2.returncode == 2 and "exists" in r2.stderr


def test_statement_file(tmp_path):
    (tmp_path / "ORCHESTRATOR.md").write_text("x")
    f = tmp_path / "stmt.txt"
    f.write_text("Is every even number > 2 a sum of two primes?\n")
    r = run(["toy-goldbach", "--title", "Goldbach", "--source", "user", "--statement-file", str(f)], tmp_path)
    assert r.returncode == 0, r.stderr
    assert "two primes" in (tmp_path / "problems" / "toy-goldbach" / "statement.md").read_text()


def test_bad_slug_rejected(tmp_path):
    (tmp_path / "ORCHESTRATOR.md").write_text("x")
    r = run(["Not A Slug", "--title", "T", "--source", "s", "--statement", "x"], tmp_path)
    assert r.returncode == 2
    assert not (tmp_path / "problems").exists()
