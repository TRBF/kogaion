"""GET /board: the public, cached, CORS-open view of the shared ledger that the website reads."""
import importlib.util, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
P = {"statement_verbatim": "Is every even integer greater than 2 the sum of two primes?",
     "source_citation": "Goldbach, letter to Euler, 1742", "title": "Goldbach conjecture",
     "local_slug": "goldbach", "source_key": "wiki:Goldbach_conjecture", "source_url": "https://example.org/goldbach"}

def _snapshot_module():
    spec = importlib.util.spec_from_file_location("shared_snapshot", ROOT / "scripts" / "shared_snapshot.py")
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m

def _seed(client, lab, maintainer):
    pid = client.post("/problems", json=P, headers=lab["headers"]).json()["problem_id"]
    assert client.post("/assessments", json={"problem_id": pid, "N": 3, "T": 0.2, "lit_verdict": "open", "local_status": "OPEN"}, headers=maintainer["headers"]).status_code == 200
    assert client.post("/claims", json={"problem_id": pid}, headers=lab["headers"]).status_code in (200, 201)
    return pid

def test_board_needs_no_key_and_has_the_snapshot_shape(client, lab, maintainer):
    client.app.state.board_ttl = 0
    pid = _seed(client, lab, maintainer)
    r = client.get("/board")
    assert r.status_code == 200
    assert r.headers["access-control-allow-origin"] == "*"
    assert r.headers["cache-control"] == "public, max-age=60"
    d = r.json()
    assert set(d) == {"fetched_at", "problems", "submissions"} and d["fetched_at"]
    assert [p["id"] for p in d["problems"]] == [pid]
    p = d["problems"][0]
    assert set(p) == {"id", "slug", "title", "source_key", "source_url", "status", "live_claims", "claims", "assessment", "verdicts", "accepted"}
    assert p["slug"] == "goldbach" and p["status"] == "CLAIMED" and p["live_claims"] == 1 and p["claims"][0]["lab"].startswith("lab-")
    assert p["assessment"] == {"N": 3.0, "T": 0.2, "labs": 0, "lit_verdict": "open", "maintainer": True}  # the maintainer row is not counted as a lab
    assert d["submissions"] == []

def test_board_equals_what_the_snapshot_script_builds(client, lab, maintainer):
    client.app.state.board_ttl = 0
    _seed(client, lab, maintainer)
    snap = _snapshot_module()
    problems = client.get("/problems", headers=lab["headers"]).json()
    submissions = client.get("/submissions", headers=lab["headers"]).json()
    want = snap.build(problems, submissions, "T")
    got = client.get("/board").json(); got["fetched_at"] = "T"
    assert got == want

def test_board_is_cached_for_the_ttl(client, lab, maintainer):
    _seed(client, lab, maintainer)               # default TTL (60 s): the first read fills the cache
    assert len(client.get("/board").json()["problems"]) == 1
    client.post("/problems", json={**P, "local_slug": "second", "source_key": "wiki:Twin_prime", "title": "Twin prime conjecture", "confirm_new": True}, headers=lab["headers"])
    assert len(client.get("/board").json()["problems"]) == 1   # still the cached body
    client.app.state.board_ttl = 0
    assert len(client.get("/board").json()["problems"]) == 2

def test_board_rejects_writes(client):
    assert client.post("/board", json={}).status_code == 405
