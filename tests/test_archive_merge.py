import sys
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
        if "/pulls/" in path and path.endswith("/merge"): self.merged.append((int(path.split("/")[-2]), body)); return 200, {"merged": True}
        if "/pulls/" in path:
            n = int(path.rsplit("/", 1)[1]); pr = next(p for p in self.pulls if p["number"] == n)
            return 200, {**pr, "mergeable_state": self.states.get(n, "clean")}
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

def test_run_merges_only_old_green_clean_bot_prs():
    W = am.ARCHIVE_VETO_HOURS
    fake = FakeGH([_pr(1, ["bot"], W + 1), _pr(2, ["bot"], W / 2), _pr(3, ["bot", "informal"], 99), _pr(4, ["bot"], 30), _pr(5, ["bot"], 30)],
                  states={4: "blocked"}, runs={"sha5": [{"name": "check", "status": "completed", "conclusion": "failure"}]})
    out = am.run(_client(fake), now=NOW)
    assert fake.merged == [(1, {"merge_method": "squash", "sha": "sha1"})]
    assert any("#2 skip: veto window open" in l for l in out) and any("#3 skip: informal" in l for l in out)
    assert any("#4 skip: mergeable_state blocked" in l for l in out) and any("#5 skip: not green" in l for l in out)

def test_dry_run_merges_nothing():
    fake = FakeGH([_pr(1, ["bot"], am.ARCHIVE_VETO_HOURS + 1)])
    assert am.run(_client(fake), now=NOW, dry=True) == ["#1 would merge"] and fake.merged == []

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
