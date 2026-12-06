"""GET /leaderboard: public, cached, CORS-open ranking of GitHub users by accepted Lean submissions."""
import json
from .conftest import gh

P = {"statement_verbatim": "Is every even integer greater than 2 the sum of two primes?", "source_citation": "Goldbach 1742",
     "title": "Goldbach conjecture", "local_slug": "goldbach", "source_key": "wiki:Goldbach_conjecture"}

def _register(client, i, login):
    r = client.post("/labs", json={"name": login, "accept_licence": True, "github_token": gh(i, login)})
    assert r.status_code == 201, r.text
    j = r.json(); return {"id": j["lab_id"], "headers": {"Authorization": f"Bearer {j['key']}"}}

def _problem(client, lab, slug, title):
    r = client.post("/problems", json={**P, "local_slug": slug, "source_key": f"wiki:{slug}", "title": title, "confirm_new": True}, headers=lab["headers"])
    assert r.status_code in (200, 201), r.text
    return r.json()["problem_id"]

def _accepted(db, pid, lab, fidelity, novelty, when, kind="lean"):
    return str(db.one("""INSERT INTO submissions(problem_id, lab_id, kind, claimed_status, manifest, worker_state, build_verdict,
                           fidelity_verdict, novelty_verdict, accepted_at, archive_pr)
                         VALUES (%s,%s,%s,'SOLVED_FORMAL','{}','done','pass',%s,%s,%s,'https://github.com/TRBF/kogaion/pull/1') RETURNING id""",
                      (pid, lab["id"], kind, fidelity, novelty, when))["id"])

def test_leaderboard_is_public_cached_and_ranked(client, db):
    client.app.state.board_ttl = 0
    ada, bob, carl = _register(client, 11, "ada"), _register(client, 12, "bob"), _register(client, 11, "ada")   # carl is ada's second lab
    p1, p2, p3 = _problem(client, ada, "one", "One"), _problem(client, bob, "two", "Two"), _problem(client, ada, "three", "Three")
    s1 = _accepted(db, p1, ada, "pass", "new", "2026-12-01T10:00:00+00:00")          # ada: formal, self-posted
    s2 = _accepted(db, p2, carl, "partial", "new", "2026-12-02T10:00:00+00:00")      # ada's other lab: partial
    s3 = _accepted(db, p3, bob, "pass", "known", "2026-12-03T10:00:00+00:00")        # bob: known
    _accepted(db, p3, bob, "pass", "new", "2026-12-04T10:00:00+00:00", kind="informal")   # informal: never counts
    db.exec("INSERT INTO submissions(problem_id, lab_id, kind, claimed_status, manifest, worker_state, build_verdict, fidelity_verdict) VALUES (%s,%s,'lean','PARTIAL','{}','done','pass','fail')", (p1, bob["id"]))
    r = client.get("/leaderboard")
    assert r.status_code == 200 and r.headers["access-control-allow-origin"] == "*" and r.headers["cache-control"] == "public, max-age=60"
    d = r.json()
    assert set(d) == {"fetched_at", "skipped", "users"} and d["fetched_at"].endswith("+00:00") and d["skipped"] == 0
    assert [(u["rank"], u["login"], u["github_id"], u["labs"], u["formal"], u["partial"], u["reproof"], u["known"], u["self_posted"]) for u in d["users"]] == \
           [(1, "ada", 11, 2, 1, 1, 0, 0, 1), (2, "bob", 12, 1, 0, 0, 0, 1, 0)]
    a = d["users"][0]
    assert a["avatar"].endswith("/u/11?v=4") and a["first_accepted_at"] == "2026-12-01T10:00:00+00:00" and a["last_accepted_at"] == "2026-12-02T10:00:00+00:00"
    assert [(s["submission_id"], s["slug"], s["outcome"], s["self_posted"]) for s in a["solves"]] == [(s2, "two", "partial", False), (s1, "one", "formal", True)]
    assert a["solves"][0]["archive_pr"].startswith("https://github.com/") and "summary" not in json.dumps(d)
    assert d["users"][1]["solves"][0]["submission_id"] == s3

def test_leaderboard_is_cached_for_the_ttl_and_omits_unlinked_labs(client, db, lab):
    ada = _register(client, 21, "ada")
    pid = _problem(client, ada, "one", "One")
    _accepted(db, pid, lab, "pass", "new", "2026-12-01T10:00:00+00:00")        # `lab` fixture has no GitHub identity
    assert client.get("/leaderboard").json()["users"] == []                     # default TTL: fills the cache
    _accepted(db, pid, ada, "pass", "new", "2026-12-02T10:00:00+00:00")
    assert client.get("/leaderboard").json()["users"] == []                     # still cached
    client.app.state.board_ttl = 0
    assert [u["login"] for u in client.get("/leaderboard").json()["users"]] == ["ada"]

def test_leaderboard_rejects_writes(client):
    assert client.post("/leaderboard", json={}).status_code == 405
