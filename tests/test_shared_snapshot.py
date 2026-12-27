import json, sys
from pathlib import Path
import pytest
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import shared_snapshot as ss

PROBLEMS = {"problems": [
    {"id": "p2", "canonical_slug": "zeta", "title": "Zeta", "source_key": None, "source_url": None, "status": "OPEN", "live_claims": 0, "claims": [], "assessment": {"N": 3, "T": 0.2, "labs": 0, "lit_verdict": "open", "maintainer": True}, "accepted": None},
    {"id": "p1", "canonical_slug": "alpha", "title": "Alpha", "source_key": "erdos:1", "source_url": "https://e/1", "status": "SOLVED_FORMAL", "live_claims": 1,
     "claims": [{"lab": "lab-abc123", "since": "2026-12-01T00:00:00+00:00"}], "assessment": None,
     "accepted": {"submission_id": "s1", "summary": "proved", "novelty": "independent_reproof", "fidelity": "pass", "axioms": ["propext", "Lean.ofReduceBool"], "lab": "kogaion"}},
], "aliases": {}}
SUBS = {"submissions": [
    {"id": "s1", "problem_id": "p1", "lab": "kogaion", "kind": "lean", "claimed_status": "SOLVED_FORMAL", "summary": "SECRET PROSE", "worker_state": "done",
     "build_verdict": "pass", "fidelity_verdict": "pass", "novelty_verdict": "independent_reproof", "axioms": [], "accepted_at": "2026-12-01T10:00:00+00:00", "archive_pr": None, "created_at": "2026-12-01T09:00:00+00:00"},
    {"id": "s2", "problem_id": "p2", "lab": "lab-def456", "kind": "lean", "claimed_status": "PARTIAL", "summary": "SECRET PROSE", "worker_state": "queued",
     "build_verdict": None, "fidelity_verdict": None, "novelty_verdict": None, "axioms": None, "accepted_at": None, "archive_pr": None, "created_at": "2026-12-02T09:00:00+00:00"}]}

LB = {"fetched_at": "2026-12-02T12:00:00+00:00", "skipped": 0, "users": [
    {"rank": 1, "github_id": 1, "login": "ada", "avatar": "https://a/1", "labs": 1, "formal": 1, "partial": 0, "reproof": 0, "known": 0, "self_posted": 0,
     "first_accepted_at": "2026-12-01T10:00:00+00:00", "last_accepted_at": "2026-12-01T10:00:00+00:00",
     "solves": [{"submission_id": "s1", "problem_id": "p1", "slug": "alpha", "title": "Alpha", "source_url": "https://e/1", "outcome": "formal",
                 "accepted_at": "2026-12-01T10:00:00+00:00", "archive_pr": None, "self_posted": False}]}]}

@pytest.fixture
def env(tmp_path, monkeypatch):
    out = tmp_path / "shared.json"; out_lb = tmp_path / "leaderboard.json"
    monkeypatch.setattr(ss, "OUT", str(out)); monkeypatch.setattr(ss, "OUT_LEADERBOARD", str(out_lb))
    monkeypatch.setenv("KOGAION_SNAPSHOT_KEY", "k")
    calls = {"fail": False, "fail_lb": False, "seen": [], "lb": LB}
    def fake_get(api, key, path):
        calls["seen"].append((api, key, path))
        if calls["fail"]: raise ss.urllib.error.URLError("down")
        if calls["fail_lb"] and path == "leaderboard": raise ss.urllib.error.URLError("down")
        return PROBLEMS if path == "problems" else SUBS if path == "submissions" else calls["lb"]
    monkeypatch.setattr(ss, "get", fake_get)
    return out, calls

def test_build_shapes_and_orders():
    doc = ss.build(PROBLEMS, SUBS, "2026-12-02T12:00:00+00:00")
    assert [p["slug"] for p in doc["problems"]] == ["alpha", "zeta"]
    a = doc["problems"][0]
    assert a["accepted"]["flags"] == ["independent_reproof"] and a["claims"][0]["lab"] == "lab-abc123"
    assert [s["id"] for s in doc["submissions"]] == ["s2", "s1"]
    assert "summary" not in doc["submissions"][0] and "SECRET" not in json.dumps(doc["submissions"])
    assert doc["submissions"][0]["gates"] == {"build": None, "fidelity": None, "novelty": None}

def test_main_writes_then_reports_unchanged(env, capsys):
    out, calls = env
    assert ss.main() == 0 and capsys.readouterr().out.strip() == "changed"
    first = json.loads(out.read_text())
    assert ss.main() == 0 and capsys.readouterr().out.strip() == "unchanged"
    assert json.loads(out.read_text())["fetched_at"] == first["fetched_at"]

def test_main_refreshes_fetched_at_after_twelve_hours(env, capsys):
    out, calls = env
    ss.main(); capsys.readouterr()
    doc = json.loads(out.read_text()); doc["fetched_at"] = "2020-01-01T00:00:00+00:00"; out.write_text(json.dumps(doc))
    assert ss.main() == 0 and capsys.readouterr().out.strip() == "changed"
    assert json.loads(out.read_text())["fetched_at"] != "2020-01-01T00:00:00+00:00"

def test_failure_keeps_previous_file(env, capsys):
    out, calls = env
    ss.main(); before = out.read_text(); calls["fail"] = True
    with pytest.raises(SystemExit) as e:
        ss.main()
    assert e.value.code != 0 and out.read_text() == before

def test_http_exception_keeps_previous_file(env, monkeypatch, capsys):
    out, calls = env
    ss.main(); before = out.read_text()

    def raise_http_exception(api, key, path):
        raise ss.http.client.HTTPException("bad chunk")
    monkeypatch.setattr(ss, "get", raise_http_exception)
    with pytest.raises(SystemExit) as e:
        ss.main()
    assert e.value.code != 0 and out.read_text() == before


def test_cli_flags_override_env_and_write_atomically(env, tmp_path, capsys):
    out, calls = env
    other = tmp_path / "sub" / "x.json"; other.parent.mkdir()
    assert ss.main(["--api", "http://api.test/", "--key", "cli-key", "--out", str(other)]) == 0
    assert calls["seen"][0][:2] == ("http://api.test/", "cli-key") and not out.exists()
    assert json.loads(other.read_text())["problems"][0]["slug"] == "alpha"
    assert sorted(p.name for p in other.parent.iterdir()) == ["x.json"]  # no temp file left behind

def test_placeholder_counts_as_changed(env, capsys):
    out, calls = env
    out.write_text('{"fetched_at": null, "problems": [], "submissions": []}\n')
    assert ss.main() == 0 and capsys.readouterr().out.strip() == "changed"

def test_missing_key_exits_nonzero(env, monkeypatch):
    monkeypatch.delenv("KOGAION_SNAPSHOT_KEY")
    with pytest.raises(SystemExit) as e:
        ss.main()
    assert e.value.code != 0

def test_get_sends_bearer_key(monkeypatch):
    import io
    seen = {}
    class R(io.BytesIO):
        def __enter__(self): return self
        def __exit__(self, *a): return False
    def fake(req, timeout=60):
        seen["url"], seen["auth"] = req.full_url, req.get_header("Authorization")
        return R(b'{"ok": 1}')
    monkeypatch.setattr(ss.urllib.request, "urlopen", fake)
    assert ss.get("http://api.test/", "k1", "submissions") == {"ok": 1}
    assert seen == {"url": "http://api.test/submissions", "auth": "Bearer k1"}

def test_main_writes_the_leaderboard_next_to_the_board(env, capsys):
    out, calls = env
    assert ss.main() == 0 and capsys.readouterr().out.strip() == "changed"
    lb = json.loads((out.parent / "leaderboard.json").read_text())
    assert lb["users"][0]["login"] == "ada" and lb["fetched_at"] and ("x", "k", "leaderboard") not in calls["seen"]
    assert [c[2] for c in calls["seen"]] == ["problems", "submissions", "leaderboard"]

def test_leaderboard_change_alone_is_a_change(env, capsys):
    out, calls = env
    ss.main(); capsys.readouterr()
    assert ss.main() == 0 and capsys.readouterr().out.strip() == "unchanged"
    calls["lb"] = {**LB, "users": []}
    assert ss.main() == 0 and capsys.readouterr().out.strip() == "changed"
    assert json.loads((out.parent / "leaderboard.json").read_text())["users"] == []

def test_leaderboard_failure_keeps_both_files(env, capsys):
    out, calls = env
    ss.main(); before = (out.read_text(), (out.parent / "leaderboard.json").read_text()); calls["fail"] = True
    with pytest.raises(SystemExit):
        ss.main()
    assert (out.read_text(), (out.parent / "leaderboard.json").read_text()) == before

def test_leaderboard_failure_still_refreshes_the_board(env, capsys):
    out, calls = env
    ss.main(); capsys.readouterr()
    lb_path = out.parent / "leaderboard.json"
    board_before = out.read_text(); lb_before = lb_path.read_text()
    doc = json.loads(board_before); doc["fetched_at"] = "2020-01-01T00:00:00+00:00"; out.write_text(json.dumps(doc))
    calls["fail_lb"] = True
    with pytest.raises(SystemExit) as e:
        ss.main()
    err = capsys.readouterr().err
    assert e.value.code != 0 and e.value.code
    assert "leaderboard failed" in err
    assert json.loads(out.read_text())["fetched_at"] != "2020-01-01T00:00:00+00:00"  # the board file was refreshed
    assert lb_path.read_text() == lb_before  # the leaderboard file kept its previous content

def _flaky(monkeypatch, *errors):
    """_get_once raises each of `errors` in turn, then answers; returns the recorded sleeps."""
    left, slept = list(errors), []
    def once(api, key, path):
        if left: raise left.pop(0)
        return {"ok": path}
    monkeypatch.setattr(ss, "_get_once", once); monkeypatch.setattr(ss, "SLEEP", slept.append)
    return slept

def _http(code):
    return ss.urllib.error.HTTPError("http://api.test/problems", code, "x", {}, None)

def test_get_retries_5xx_and_network_failures(monkeypatch):
    slept = _flaky(monkeypatch, _http(503), ss.urllib.error.URLError("reset"))
    assert ss.get("http://api.test", "k", "problems") == {"ok": "problems"} and slept == [2, 5]

def test_get_gives_up_after_the_last_delay(monkeypatch):
    slept = _flaky(monkeypatch, *[_http(500)] * 4)
    with pytest.raises(ss.urllib.error.HTTPError):
        ss.get("http://api.test", "k", "problems")
    assert slept == list(ss.RETRY_DELAYS)

def test_get_does_not_retry_a_4xx(monkeypatch):
    slept = _flaky(monkeypatch, _http(401))
    with pytest.raises(ss.urllib.error.HTTPError):
        ss.get("http://api.test", "k", "problems")
    assert slept == []
