import json, subprocess, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts"))
import archive_merge as am
from api.github_client import GitHubClient

NOW = datetime(2026, 12, 3, 12, 0, tzinfo=timezone.utc)
BOT_LOGIN = "kogaion-archive-bot[bot]"
def _pr(n, labels, hours_old, draft=False, head_ref="bot/p1-abc123", base_ref="main", user_type="Bot", user_login=BOT_LOGIN):
    return {"number": n, "labels": [{"name": l} for l in labels], "created_at": (NOW - timedelta(hours=hours_old)).isoformat().replace("+00:00", "Z"),
            "draft": draft, "head": {"sha": f"sha{n}", "ref": head_ref}, "base": {"ref": base_ref},
            "user": {"type": user_type, "login": user_login}}

class FakeGH:
    def __init__(self, pulls, states=None, runs=None):
        self.pulls, self.states, self.runs, self.merged = pulls, states or {}, runs or {}, []
    def __call__(self, method, url, body, headers):
        path = url.split("api.github.com", 1)[1]
        if path.endswith("/pulls?state=open&per_page=100"): return 200, self.pulls
        if "/pulls/" in path:
            n = int(path.rsplit("/", 1)[1]); pr = next(p for p in self.pulls if p["number"] == n)
            return 200, {**pr, "title": f"archive: p{n}", "mergeable_state": self.states.get(n, "clean")}
        if "/check-runs" in path:
            sha = path.split("/commits/")[1].split("/")[0]
            return 200, {"check_runs": self.runs.get(sha, [{"name": "check", "status": "completed", "conclusion": "success"},
                                                           {"name": "archive-pr", "status": "completed", "conclusion": "success"}])}
        return 500, {"message": path}

def _client(fake): return GitHubClient("o/r", "tok", transport=fake)

def test_eligibility_rules():
    W = am.ARCHIVE_VETO_HOURS
    assert am.eligible(_pr(1, ["bot"], W + 0.5), NOW) == (True, "eligible")
    assert am.eligible(_pr(2, ["bot"], W - 0.5), NOW)[0] is False
    assert am.eligible(_pr(3, ["bot", "veto"], 48), NOW) == (False, "vetoed")
    assert am.eligible(_pr(4, ["bot", "informal"], 48), NOW) == (False, "informal: never auto-merged")
    assert am.eligible(_pr(5, ["enhancement"], 48), NOW) == (False, "not a bot PR")
    assert am.eligible(_pr(6, ["bot"], 48, draft=True), NOW) == (False, "draft")
    assert am.eligible(_pr(7, ["bot"], 48, head_ref="feature/x"), NOW) == (False, "head ref is not a bot/ branch")
    assert am.eligible(_pr(8, ["bot"], 48, base_ref="develop"), NOW) == (False, "base ref is not main")
    assert am.eligible(_pr(9, ["bot"], 48, user_type="User"), NOW) == (False, "author is not a Bot")
    assert am.eligible(_pr(10, ["bot"], 48, user_login="someone-else[bot]"), NOW) == (False, f"author is not {BOT_LOGIN}")

class FakeMerger:
    def __init__(self, fail=()):
        self.calls, self.fail = [], set(fail)
    def __call__(self, number, head_ref, head_sha, title):
        self.calls.append((number, head_ref, head_sha, title))
        return (False, "merge conflict outside ledger.jsonl: ['x']") if number in self.fail else (True, f"deadbeef{number}")

def test_run_merges_only_old_green_unblocked_bot_prs():
    W = am.ARCHIVE_VETO_HOURS
    fake = FakeGH([_pr(1, ["bot"], W + 1), _pr(2, ["bot"], W / 2), _pr(3, ["bot", "informal"], 99), _pr(4, ["bot"], 30), _pr(5, ["bot"], 30),
                   _pr(6, ["bot"], 30), _pr(7, ["bot"], 30)],
                  states={4: "blocked", 6: "dirty", 7: "unknown"}, runs={"sha5": [{"name": "check", "status": "completed", "conclusion": "failure"}]})
    merger = FakeMerger(fail={7})
    out = am.run(_client(fake), now=NOW, merger=merger)
    assert [c[:3] for c in merger.calls] == [(1, "bot/p1-abc123", "sha1"), (6, "bot/p1-abc123", "sha6"), (7, "bot/p1-abc123", "sha7")]
    assert merger.calls[0][3] == "archive: p1"
    assert "#1 merged deadbee" in out and "#6 merged deadbee" in out   # dirty on GitHub (ledger conflict) still merges via git
    assert any(l.startswith("#7 merge failed: merge conflict outside") for l in out)
    assert any("#2 skip: veto window open" in l for l in out) and any("#3 skip: informal" in l for l in out)
    assert any("#4 skip: mergeable_state blocked" in l for l in out) and any("#5 skip: not green" in l for l in out)

def test_dry_run_merges_nothing():
    fake = FakeGH([_pr(1, ["bot"], am.ARCHIVE_VETO_HOURS + 1)]); merger = FakeMerger()
    assert am.run(_client(fake), now=NOW, dry=True, merger=merger) == ["#1 would merge"] and merger.calls == []

def test_newest_run_per_check_name_wins():
    old_fail = {"name": "check", "status": "completed", "conclusion": "failure", "started_at": "2026-12-01T21:06:30Z"}
    new_ok = {"name": "check", "status": "completed", "conclusion": "success", "started_at": "2026-12-01T21:06:52Z"}
    shape = {"name": "archive-pr", "status": "completed", "conclusion": "success", "started_at": "2026-12-01T21:06:52Z"}
    assert am.checks_green(_client(FakeGH([], runs={"s": [old_fail, new_ok, shape]})), "s") == (True, "green")
    assert am.checks_green(_client(FakeGH([], runs={"s": [new_ok, {**old_fail, "started_at": "2026-12-01T22:00:00Z"}, shape]})), "s")[0] is False
    assert am.checks_green(_client(FakeGH([], runs={"s": [new_ok]})), "s")[0] is False   # shape check missing

# --- git_merge against a real repository ---------------------------------------------------------------------------
def _sh(cwd, *a, env=None):
    return subprocess.run(["git", "-C", str(cwd), *am.GIT_IDENTITY, *a], check=True, capture_output=True, text=True).stdout.strip()

def _repo(tmp_path):
    """bare origin with main (ledger: 2 lines) and bot/p1-abc123 (ledger +1 line, one new file); main then gains a 3rd line."""
    origin = tmp_path / "origin.git"; subprocess.run(["git", "init", "-q", "--bare", "-b", "main", str(origin)], check=True)
    src = tmp_path / "src"; subprocess.run(["git", "clone", "-q", str(origin), str(src)], check=True, capture_output=True)
    (src / "ledger.jsonl").write_text('{"id": 1}\n{"id": 2}\n'); (src / "README.md").write_text("hi\n")
    _sh(src, "add", "-A"); _sh(src, "commit", "-qm", "base"); _sh(src, "push", "-q", "origin", "HEAD:main")
    _sh(src, "checkout", "-qb", "bot/p1-abc123")
    (src / "ledger.jsonl").write_text('{"id": 1}\n{"id": 2}\n{"id": "bot"}\n'); (src / "p1.md").write_text("x\n")
    _sh(src, "add", "-A"); _sh(src, "commit", "-qm", "archive p1"); head = _sh(src, "rev-parse", "HEAD")
    _sh(src, "push", "-q", "origin", "bot/p1-abc123")
    _sh(src, "checkout", "-q", "main")
    (src / "ledger.jsonl").write_text('{"id": 1}\n{"id": 2}\n{"id": "other"}\n'); _sh(src, "commit", "-qam", "other archive"); _sh(src, "push", "-q", "origin", "main")
    work = tmp_path / "work"; subprocess.run(["git", "clone", "-q", str(origin), str(work)], check=True, capture_output=True)
    return origin, src, work, head

def test_git_merge_unions_ledger_and_pushes_main(tmp_path):
    origin, src, work, head = _repo(tmp_path)
    ok, sha = am.git_merge(str(work), 7, "bot/p1-abc123", head, "archive: p1")
    assert ok, sha
    assert _sh(origin, "rev-parse", "main") == sha
    lines = _sh(origin, "show", "main:ledger.jsonl").splitlines()
    assert sorted(str(json.loads(l)["id"]) for l in lines) == ["1", "2", "bot", "other"]
    assert _sh(origin, "show", "main:p1.md") == "x"
    assert _sh(origin, "merge-base", "--is-ancestor", head, "main") == ""   # GitHub marks the PR merged
    assert "(#7)" in _sh(origin, "log", "-1", "--format=%s", "main")
    assert _sh(work, "status", "--porcelain") == ""

def test_git_merge_refuses_other_conflicts_and_moved_heads(tmp_path):
    origin, src, work, head = _repo(tmp_path)
    (src / "README.md").write_text("main changed\n"); _sh(src, "commit", "-qam", "readme"); _sh(src, "push", "-q", "origin", "main")
    _sh(src, "checkout", "-q", "bot/p1-abc123"); (src / "README.md").write_text("bot changed\n"); _sh(src, "commit", "-qam", "readme bot")
    head2 = _sh(src, "rev-parse", "HEAD"); _sh(src, "push", "-q", "origin", "bot/p1-abc123")
    before = _sh(origin, "rev-parse", "main")
    ok, msg = am.git_merge(str(work), 7, "bot/p1-abc123", head, "archive: p1")
    assert not ok and "no longer" in msg
    ok, msg = am.git_merge(str(work), 7, "bot/p1-abc123", head2, "archive: p1")
    assert not ok and "conflict outside ledger.jsonl" in msg and "README.md" in msg
    assert _sh(origin, "rev-parse", "main") == before and _sh(work, "status", "--porcelain") == ""

def test_git_merge_rejects_bad_ledger_lines(tmp_path):
    origin, src, work, head = _repo(tmp_path)
    _sh(src, "checkout", "-q", "bot/p1-abc123"); (src / "ledger.jsonl").write_text('{"id": 1}\n{"id": 2}\nnot json\n')
    _sh(src, "commit", "-qam", "broken"); head2 = _sh(src, "rev-parse", "HEAD"); _sh(src, "push", "-q", "origin", "bot/p1-abc123")
    before = _sh(origin, "rev-parse", "main")
    ok, msg = am.git_merge(str(work), 7, "bot/p1-abc123", head2, "archive: p1")
    assert not ok and "rejected" in msg and "unparsable lines [" in msg
    assert _sh(origin, "rev-parse", "main") == before and _sh(work, "status", "--porcelain") == ""

def test_main_needs_token(monkeypatch):
    monkeypatch.delenv("GITHUB_TOKEN", raising=False)
    assert am.main(["--repo", "o/r"]) == 2

def _runs(*pairs):
    return [{"name": n, "status": "completed", "conclusion": c} for n, c in pairs]

def test_checks_green_requires_the_archive_pr_shape_job():
    def green(runs):
        return am.checks_green(_client(FakeGH([], runs={"s": runs})), "s")
    assert am.REQUIRED_CHECKS == ("archive-pr",)
    ok, why = green(_runs(("check", "success"), ("api", "success")))
    assert ok is False and "archive-pr" in why                         # all green, but the shape check never ran
    ok, why = green(_runs(("check", "success"), ("archive-pr", "skipped")))
    assert ok is False and "archive-pr" in why                         # skipped is not a pass for the shape check
    assert green(_runs(("check", "success"), ("archive-pr", "success")))[0] is True
    assert green(_runs(("check", "failure"), ("archive-pr", "success")))[0] is False
    assert green(_runs(("check", "skipped"), ("archive-pr", "success")))[0] is True   # other jobs may still be skipped
