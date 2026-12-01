import pytest
from worker.api_client import ApiClient, ApiUnavailable

class FakeTransport:
    def __init__(self, responses): self.responses = list(responses); self.calls = []
    def __call__(self, method, url, body, headers):
        self.calls.append((method, url, body, headers)); return self.responses.pop(0)

def test_lease_returns_job_or_none_and_sends_bearer():
    t = FakeTransport([(200, {"id": "s1", "lease_token": "tok", "payload_b64": "", "payload_sha256": "", "manifest": {}, "problem_id": "p"}), (204, None)])
    c = ApiClient("https://api.example.test", "wk", transport=t)
    assert c.lease()["lease_token"] == "tok" and c.lease() is None
    assert t.calls[0][1] == "https://api.example.test/worker/lease" and t.calls[0][3]["Authorization"] == "Bearer wk"

def test_lease_raises_on_5xx_and_network():
    c = ApiClient("https://api.example.test", "wk", transport=FakeTransport([(503, {"error": "db"}), (0, {"error": "network"})]))
    with pytest.raises(ApiUnavailable): c.lease()
    with pytest.raises(ApiUnavailable): c.lease()

def test_verdict_body_carries_lease_token():
    t = FakeTransport([(200, {"ok": True, "accepted": False})])
    c = ApiClient("https://api.example.test", "wk", transport=t)
    st, j = c.verdict("s1", "tok", "fail:axioms", "lean / mathlib r", "", ["sorryAx"], "log")
    assert st == 200 and t.calls[0][2] == {"id": "s1", "lease_token": "tok", "build_verdict": "fail:axioms", "toolchain": "lean / mathlib r",
                                           "checked_statement": "", "axioms": ["sorryAx"], "log": "log"}

def test_heartbeat_true_on_200():
    c = ApiClient("https://api.example.test", "wk", transport=FakeTransport([(200, {"ok": True}), (500, None)]))
    assert c.heartbeat("leanprover/lean4:v4.37.0-rc1", "abc") is True and c.heartbeat("x", "y") is False
