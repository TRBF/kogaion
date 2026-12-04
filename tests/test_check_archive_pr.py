import json, os, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from check_archive_pr import check, main

SID = "abc12300-1111-2222-3333-444444444444"
SUB = "problems/p1/submissions/abc123"
LINE = json.dumps({"slug": "p1", "status": "SOLVED_FORMAL", "submission_id": SID, "submitted_by": "lab-fed987"}) + "\n"

def _repo(tmp_path):
    r = tmp_path / "repo"; r.mkdir()
    def g(*a): return subprocess.run(["git", "-C", str(r), *a], check=True, capture_output=True, text=True).stdout
    g("init", "-q", "-b", "main"); g("config", "user.email", "t@t"); g("config", "user.name", "t")
    (r / "ledger.jsonl").write_text('{"slug": "old", "status": "OPEN"}\n'); (r / "README.md").write_text("x\n")
    g("add", "."); g("commit", "-qm", "base"); g("checkout", "-qb", "bot/p1-abc123")
    return r, g

def _w(r, rel, text):
    (r / rel).parent.mkdir(parents=True, exist_ok=True); (r / rel).write_text(text)

def _good(r, top=True):
    _w(r, f"{SUB}/lean/Foo.lean", "theorem t : True := trivial\n"); _w(r, f"{SUB}/review/fidelity.md", "ok\n")
    _w(r, f"{SUB}/verification-shared.md", "gates\n")
    if top:   # a new slug: the three top-level files lint_ledger needs
        for f in ("statement.md", "writeup.tex", "verification-shared.md"):
            _w(r, f"problems/p1/{f}", "x\n")
    with open(r / "ledger.jsonl", "a") as f: f.write(LINE)

def test_good_pr_passes(tmp_path):
    r, g = _repo(tmp_path); _good(r); g("add", "."); g("commit", "-qm", "archive")
    assert check(str(r), "main", "HEAD") == [] and main(["--base", "main", "--repo", str(r)]) == 0

def test_violations_each_named(tmp_path):
    r, g = _repo(tmp_path); _good(r)
    (r / f"{SUB}/lean/evil.so").write_bytes(b"\x7fELF")
    (r / "problems/p2").mkdir(); (r / "problems/p2/note.md").write_text("second slug\n")
    (r / "README.md").write_text("edited\n")
    (r / "scripts").mkdir(); (r / "scripts/x.py").write_text("print(1)\n")
    os.symlink("Foo.lean", r / f"{SUB}/lean/Link.lean")
    g("add", "."); g("commit", "-qm", "bad")
    errs = "\n".join(check(str(r), "main", "HEAD"))
    for needle in [f"extension not in allowlist: {SUB}/lean/evil.so", "more than one problem slug", "outside problems/<slug>/: README.md",
                   "outside problems/<slug>/: scripts/x.py", f"symlink: {SUB}/lean/Link.lean"]:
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
    assert "archive PR must add files under problems/<slug>/submissions/<id6>/" in errs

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

def _commit(r, g, msg="archive"):
    g("add", "-A"); g("commit", "-qm", msg)

def test_second_submission_adds_only_its_own_directory(tmp_path):
    r, g = _repo(tmp_path)
    g("checkout", "-q", "main"); _good(r); _commit(r, g, "first submission merged")
    g("checkout", "-qb", "bot/p1-def456")
    sid2 = "def45600-1111-2222-3333-444444444444"
    _w(r, "problems/p1/submissions/def456/lean/Bar.lean", "theorem u : True := trivial\n")
    _w(r, "problems/p1/submissions/def456/verification-shared.md", "gates\n")
    with open(r / "ledger.jsonl", "a") as f: f.write(LINE.replace(SID, sid2))
    _commit(r, g)
    assert check(str(r), "main", "HEAD") == []

def test_payload_files_at_the_slug_top_level_are_refused(tmp_path):
    r, g = _repo(tmp_path); _good(r)
    _w(r, "problems/p1/lean/Foo.lean", "theorem t : True := trivial\n"); _w(r, "problems/p1/review/novelty.md", "forged\n")
    _commit(r, g)
    errs = "\n".join(check(str(r), "main", "HEAD"))
    assert "not under problems/p1/submissions/<id6>/: problems/p1/lean/Foo.lean" in errs
    assert "not under problems/p1/submissions/<id6>/: problems/p1/review/novelty.md" in errs

def test_top_level_files_only_as_additions(tmp_path):
    r, g = _repo(tmp_path)
    g("checkout", "-q", "main"); _w(r, "problems/p1/statement.md", "# old\n"); _commit(r, g, "statement on main")
    g("checkout", "-q", "bot/p1-abc123"); g("reset", "-q", "--hard", "main")
    _good(r)   # rewrites statement.md: a modification of a file already on main
    _commit(r, g)
    assert any("only additions" in e and "problems/p1/statement.md" in e for e in check(str(r), "main", "HEAD"))

def test_submission_directory_must_match_the_ledger_line(tmp_path):
    r, g = _repo(tmp_path); _good(r)
    with open(r / "ledger.jsonl", "w") as f:
        f.write('{"slug": "old", "status": "OPEN"}\n' + LINE.replace(SID, "fed98700-1111-2222-3333-444444444444"))
    _commit(r, g)
    assert any("submissions/abc123/ does not match submission_id" in e for e in check(str(r), "main", "HEAD"))

def test_exactly_one_submission_directory(tmp_path):
    r, g = _repo(tmp_path); _good(r)
    _w(r, "problems/p1/submissions/fed987/x.md", "second\n"); _w(r, "problems/p1/submissions/NOTHEX/y.md", "bad\n")
    _commit(r, g)
    errs = "\n".join(check(str(r), "main", "HEAD"))
    assert "more than one submission directory" in errs and "bad submission directory: problems/p1/submissions/NOTHEX/y.md" in errs

def test_top_level_files_without_a_submission_directory_fail(tmp_path):
    r, g = _repo(tmp_path)
    for f in ("statement.md", "writeup.tex", "verification-shared.md"):
        _w(r, f"problems/p1/{f}", "x\n")
    with open(r / "ledger.jsonl", "a") as f: f.write(LINE)
    _commit(r, g)
    assert "archive PR must add files under problems/<slug>/submissions/<id6>/" in check(str(r), "main", "HEAD")


def test_shape_constants_match_the_archive_bot():
    """scripts/check_archive_pr.py carries a copy of the archive bot's constants (functions/api/archive.ts)."""
    import re, check_archive_pr as c
    ts = (ROOT / "functions" / "api" / "archive.ts").read_text()
    def ts_list(name):
        m = re.search(rf"export const {name}[^=]*= \[(.*?)\];", ts, re.S)
        return re.findall(r'"([^"]+)"', m.group(1))
    assert set(ts_list("ARCHIVE_ALLOWLIST")) == c.ARCHIVE_ALLOWLIST
    assert tuple(ts_list("TOP_LEVEL_FILES")) == c.TOP_LEVEL_FILES
    assert re.search(r'export const SUBMISSIONS_DIR = "(\w+)"', ts).group(1) == c.SUBMISSIONS_DIR
    assert re.search(r"export const ARCHIVE_MAX_BYTES = (.+?);", ts).group(1).replace(" ", "") == "2*1024*1024" and c.ARCHIVE_MAX_BYTES == 2 * 1024 * 1024
    assert re.search(r"export const SLUG_RE = /(.+?)/;", ts).group(1) == c.SLUG_RE.pattern
