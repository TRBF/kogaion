import json, os, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from check_archive_pr import check, main

LINE = json.dumps({"slug": "p1", "status": "SOLVED_FORMAL", "submission_id": "s1", "submitted_by": "lab-abc123"}) + "\n"

def _repo(tmp_path):
    r = tmp_path / "repo"; r.mkdir()
    def g(*a): return subprocess.run(["git", "-C", str(r), *a], check=True, capture_output=True, text=True).stdout
    g("init", "-q", "-b", "main"); g("config", "user.email", "t@t"); g("config", "user.name", "t")
    (r / "ledger.jsonl").write_text('{"slug": "old", "status": "OPEN"}\n'); (r / "README.md").write_text("x\n")
    g("add", "."); g("commit", "-qm", "base"); g("checkout", "-qb", "bot/p1-abc123")
    return r, g

def _good(r):
    (r / "problems/p1/lean").mkdir(parents=True); (r / "problems/p1/lean/Foo.lean").write_text("theorem t : True := trivial\n")
    (r / "problems/p1/review").mkdir(); (r / "problems/p1/review/fidelity.md").write_text("ok\n")
    with open(r / "ledger.jsonl", "a") as f: f.write(LINE)

def test_good_pr_passes(tmp_path):
    r, g = _repo(tmp_path); _good(r); g("add", "."); g("commit", "-qm", "archive")
    assert check(str(r), "main", "HEAD") == [] and main(["--base", "main", "--repo", str(r)]) == 0

def test_violations_each_named(tmp_path):
    r, g = _repo(tmp_path); _good(r)
    (r / "problems/p1/lean/evil.so").write_bytes(b"\x7fELF")
    (r / "problems/p2").mkdir(); (r / "problems/p2/note.md").write_text("second slug\n")
    (r / "README.md").write_text("edited\n")
    (r / "scripts").mkdir(); (r / "scripts/x.py").write_text("print(1)\n")
    os.symlink("Foo.lean", r / "problems/p1/lean/Link.lean")
    g("add", "."); g("commit", "-qm", "bad")
    errs = "\n".join(check(str(r), "main", "HEAD"))
    for needle in ["extension not in allowlist: problems/p1/lean/evil.so", "more than one problem slug", "outside problems/<slug>/: README.md",
                   "outside problems/<slug>/: scripts/x.py", "symlink: problems/p1/lean/Link.lean"]:
        assert needle in errs, needle

def test_ledger_must_be_a_single_appended_line(tmp_path):
    r, g = _repo(tmp_path); _good(r)
    (r / "ledger.jsonl").write_text('{"slug": "old", "status": "CANDIDATE"}\n' + LINE); g("add", "."); g("commit", "-qm", "edited old")
    assert any("existing lines were edited" in e for e in check(str(r), "main", "HEAD"))
    (r / "ledger.jsonl").write_text('{"slug": "old", "status": "OPEN"}\n' + LINE + LINE); g("add", "."); g("commit", "-qm", "two lines")
    assert any("exactly one line" in e for e in check(str(r), "main", "HEAD"))
    (r / "ledger.jsonl").write_text('{"slug": "old", "status": "OPEN"}\n' + json.dumps({"slug": "p1", "status": "OPEN"}) + "\n"); g("add", "."); g("commit", "-qm", "no ids")
    errs = "\n".join(check(str(r), "main", "HEAD")); assert "lacks submission_id" in errs and "lacks submitted_by" in errs

def test_ledger_slug_must_match_and_size_cap(tmp_path, monkeypatch):
    import check_archive_pr as cap
    r, g = _repo(tmp_path); _good(r)
    (r / "ledger.jsonl").write_text('{"slug": "old", "status": "OPEN"}\n' + LINE.replace('"p1"', '"zz"')); g("add", "."); g("commit", "-qm", "wrong slug")
    assert any("does not match" in e for e in check(str(r), "main", "HEAD"))
    monkeypatch.setattr(cap, "ARCHIVE_MAX_BYTES", 10)
    assert any("exceeds" in e for e in check(str(r), "main", "HEAD"))

def test_no_problems_path_is_an_error_not_a_skip(tmp_path):
    r, g = _repo(tmp_path)
    with open(r / "ledger.jsonl", "a") as f:
        f.write(LINE)
    g("add", "."); g("commit", "-qm", "ledger only, no problems/ path")
    errs = check(str(r), "main", "HEAD")
    assert "archive PR must add files under problems/<slug>/" in errs

def test_missing_ledger_at_base_is_a_clean_error(tmp_path):
    r = tmp_path / "repo"; r.mkdir()
    def g(*a): return subprocess.run(["git", "-C", str(r), *a], check=True, capture_output=True, text=True).stdout
    g("init", "-q", "-b", "main"); g("config", "user.email", "t@t"); g("config", "user.name", "t")
    (r / "README.md").write_text("x\n")   # no ledger.jsonl at base at all
    g("add", "."); g("commit", "-qm", "base"); g("checkout", "-qb", "bot/p1-abc123")
    _good(r)   # adds problems/p1/... and appends to (newly created) ledger.jsonl
    g("add", "."); g("commit", "-qm", "archive")
    errs = check(str(r), "main", "HEAD")
    assert any("ledger.jsonl" in e and "base" in e for e in errs)
    assert main(["--base", "main", "--repo", str(r)]) == 1
