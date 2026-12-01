import io, json, sys, urllib.error, urllib.request
from pathlib import Path
import pytest
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import kogaion_sync as ks

class FakeApi:
    """Minimal in-memory stand-in for the API; records calls."""
    def __init__(self): self.calls = []; self.problems = {}; self.next = 1
    def __call__(self, method, url, body, headers, raw):
        self.calls.append((method, url, body))
        path = url.split("/", 3)[3] if url.startswith("http") else url
        if method == "POST" and path == "labs":
            return 201, {"lab_id": "11111111-2222-3333-4444-555555555555", "key": "k" * 43}
        if method == "GET" and path.startswith("problems"):
            return 200, {"problems": list(self.problems.values()), "aliases": {}}
        return 404, {"error": "not_found", "detail": path, "retry": False}

@pytest.fixture
def home(tmp_path, monkeypatch):
    monkeypatch.setattr(ks, "ROOT", tmp_path)
    for name in ("CONFIG_PATH", "OUTBOX", "REJECTED", "SHARED"):
        monkeypatch.setattr(ks, name, tmp_path / ".kogaion" / getattr(ks, name).name)
    fake = FakeApi(); monkeypatch.setattr(ks, "TRANSPORT", fake)
    return tmp_path, fake

def test_no_config_means_noop(home, capsys):
    assert ks.load_config() is None
    assert ks.main(["sync"]) == 0
    assert "no .kogaion/lab.toml" in capsys.readouterr().out

def test_register_writes_config_and_prints_key_once(home, capsys):
    tmp, fake = home
    assert ks.main(["register", "--api", "https://api.example.test", "--name", "alpha", "--accept-licence"]) == 0
    cfg = ks.load_config()
    assert cfg["api_url"] == "https://api.example.test" and cfg["lab_key"] == "k" * 43
    out = capsys.readouterr().out
    assert "k" * 43 in out and (tmp / ".kogaion" / "lab.toml").stat().st_mode & 0o077 == 0

def test_register_refuses_without_licence_flag(home):
    assert ks.main(["register", "--api", "https://x", "--name", "a"]) == 2

def test_status_shared_pulls_and_prints(home, capsys):
    tmp, fake = home
    ks.main(["register", "--api", "https://api.example.test", "--name", "alpha", "--accept-licence"])
    fake.problems["p"] = {"id": "p", "title": "Goldbach", "status": "CLAIMED", "live_claims": 1, "accepted": None, "assessment": {"N": 5, "T": 0.1}}
    assert ks.main(["status-shared"]) == 0
    assert "Goldbach" in capsys.readouterr().out and ks.SHARED.exists()

def _rec(status, **kw):
    base = {"slug": "kourovka-21-27", "status": status, "N": 3, "T": 0.1, "lit_verdict": "OPEN (high)",
            "scout_record": {"statement": "Is every element a product of two derangements?", "source": "Kourovka Notebook No. 21",
                             "source_type": "Kourovka 21.27 (T. C. Burness)"}, "title": "Kourovka 21.27"}
    base.update(kw); return base

def test_candidate_and_skipped_never_leave_the_machine(home):
    assert ks.record_transition(None, _rec("CANDIDATE")) == []
    assert ks.record_transition(_rec("CANDIDATE"), _rec("SKIPPED")) == []
    assert not ks.OUTBOX.exists()

def test_open_with_lit_verdict_emits_assess_with_source_key(home):
    out = ks.record_transition(_rec("CANDIDATE", lit_verdict=None), _rec("OPEN"))
    assert out[0]["op"] == "assess" and out[0]["source_key"] == "kourovka:21.27" and out[0]["slug"] == "kourovka-21-27"
    assert json.loads(ks.OUTBOX.read_text().splitlines()[0])["op"] == "assess"

def test_in_progress_claims_and_round_note_becomes_event(home):
    ks.record_transition(_rec("OPEN"), _rec("IN_PROGRESS"))
    out = ks.record_transition(_rec("IN_PROGRESS"), _rec("IN_PROGRESS", note="Round 1 done: 3 solvers, no progress"))
    ops = [json.loads(l)["op"] for l in ks.OUTBOX.read_text().splitlines()]
    assert ops == ["claim", "event"] and out[0]["kind"] == "round_done"

def test_stalled_emits_event_and_release(home):
    out = ks.record_transition(_rec("IN_PROGRESS"), _rec("STALLED", note="both solvers hit the same obstruction"))
    assert [o["op"] for o in out] == ["event", "release"] and out[0]["kind"] == "stalled"

def test_derive_source_key_variants():
    f = ks.derive_source_key
    assert f({"scout_record": {"source_type": "erdosproblems.com #273"}}) == "erdos:273"
    assert f({"scout_record": {"source_type": "Guy UPINT C8 / OEIS A276661"}}) == "oeis:A276661"
    assert f({"scout_record": {"source_type": "MO question 93997; WORDS list"}}) == "mo:93997"
    assert f({"scout_record": {"source": "arXiv:2301.12638 Open Question 13", "source_type": "x"}}) == "arxiv:2301.12638#OQ13"
    assert f({"scout_record": {"source_type": "West's graph theory open problems"}}) is None

def test_submit_and_review_are_noop_without_config(home, capsys):
    assert ks.main(["submit"]) == 0
    out = capsys.readouterr().out
    assert out.count("\n") == 1 and "no .kogaion/lab.toml" in out
    assert ks.main(["review"]) == 0
    out = capsys.readouterr().out
    assert out.count("\n") == 1 and "no .kogaion/lab.toml" in out

def test_submit_and_review_stub_with_config(home, capsys):
    ks.main(["register", "--api", "https://api.example.test", "--name", "alpha", "--accept-licence"])
    capsys.readouterr()
    assert ks.main(["submit", "some-slug"]) == 0
    out = capsys.readouterr().out
    assert out.count("\n") == 1 and "submit: not implemented yet" in out
    assert ks.main(["review", "some-slug"]) == 0
    out = capsys.readouterr().out
    assert out.count("\n") == 1 and "review: not implemented yet" in out

def test_request_returns_429_budget_with_retry_after(home):
    tmp, fake = home
    ks.main(["register", "--api", "https://api.example.test", "--name", "alpha", "--accept-licence"])
    cfg = ks.load_config()
    def budget_transport(method, url, body, headers, raw):
        return 429, {"error": "budget", "detail": "too many claims this hour", "retry": True, "retry_after": 120}
    ks.TRANSPORT = budget_transport
    status, j = ks.request("GET", "problems", cfg=cfg)
    assert status == 429
    assert j == {"error": "budget", "detail": "too many claims this hour", "retry": True, "retry_after": 120}

def test_request_returns_404_not_found(home):
    tmp, fake = home
    ks.main(["register", "--api", "https://api.example.test", "--name", "alpha", "--accept-licence"])
    cfg = ks.load_config()
    status, j = ks.request("GET", "nonexistent", cfg=cfg)
    assert status == 404
    assert j == {"error": "not_found", "detail": "nonexistent", "retry": False}

def test_urllib_transport_http_error_with_json_body(monkeypatch):
    body = json.dumps({"error": "budget", "detail": "slow down", "retry": True, "retry_after": 120}).encode()
    def fake_urlopen(req, timeout=60):
        raise urllib.error.HTTPError(req.full_url, 429, "Too Many Requests", {}, io.BytesIO(body))
    monkeypatch.setattr(urllib.request, "urlopen", fake_urlopen)
    status, j = ks._urllib_transport("GET", "https://x.test/problems", None, {}, None)
    assert status == 429
    assert j == {"error": "budget", "detail": "slow down", "retry": True, "retry_after": 120}

def test_urllib_transport_http_error_404(monkeypatch):
    body = json.dumps({"error": "not_found", "detail": "nonexistent", "retry": False}).encode()
    def fake_urlopen(req, timeout=60):
        raise urllib.error.HTTPError(req.full_url, 404, "Not Found", {}, io.BytesIO(body))
    monkeypatch.setattr(urllib.request, "urlopen", fake_urlopen)
    status, j = ks._urllib_transport("GET", "https://x.test/problems", None, {}, None)
    assert status == 404
    assert j == {"error": "not_found", "detail": "nonexistent", "retry": False}

def test_urllib_transport_url_error_maps_to_network_failure(monkeypatch):
    def fake_urlopen(req, timeout=60):
        raise urllib.error.URLError("no route to host")
    monkeypatch.setattr(urllib.request, "urlopen", fake_urlopen)
    status, j = ks._urllib_transport("GET", "https://x.test/problems", None, {}, None)
    # contract: network failure (no HTTP response at all) maps to status 0, retryable
    assert status == 0
    assert j["error"] == "network" and j["retry"] is True

def test_write_config_escapes_quotes_in_values(home):
    ks._write_config('https://api.example.test', 'k"ey\\with\nbackslash', 'lab"id')
    cfg = ks.load_config()
    assert cfg["lab_key"] == 'k"ey\\with\nbackslash'
    assert cfg["lab_id"] == 'lab"id'
