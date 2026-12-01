import base64
from tests.api.test_claims_events import _problem
from tests.api.test_submissions import _submit

def test_lease_verdict_and_acceptance(client, lab, worker, maintainer, db):
    pid = _problem(client, lab); sid = _submit(client, lab, pid).json()["submission_id"]
    assert client.post("/worker/lease", headers=lab["headers"]).status_code == 403
    r = client.post("/worker/lease", headers=worker["headers"]); assert r.status_code == 200
    job = r.json(); assert job["id"] == sid and base64.b64decode(job["payload_b64"]) and job["lease_token"]
    assert client.post("/worker/lease", headers=worker["headers"]).status_code == 204
    v = {"id": sid, "build_verdict": "pass", "toolchain": "lean 4.37.0 / mathlib abc", "checked_statement": "Foo.bar : True",
         "axioms": ["propext"], "log": "ok", "lease_token": job["lease_token"]}
    assert client.post("/worker/verdict", json=v, headers=worker["headers"]).status_code == 200
    assert client.post("/worker/verdict", json=v, headers=worker["headers"]).status_code == 200  # idempotent
    d = client.get(f"/submissions/{sid}", headers=lab["headers"]).json()
    assert d["worker_state"] == "done" and d["build_verdict"] == "pass" and d["axioms"] == ["propext"]
    for gate, verdict in (("fidelity", "pass"), ("novelty", "new")):
        client.post(f"/submissions/{sid}/review", json={"gate": gate, "verdict": verdict, "report": "r"}, headers=maintainer["headers"])
    assert client.get(f"/submissions/{sid}", headers=lab["headers"]).json()["accepted_at"]

def test_expired_lease_requeues_then_dies_after_three(client, lab, worker, db):
    pid = _problem(client, lab); sid = _submit(client, lab, pid).json()["submission_id"]
    for i in range(3):
        assert client.post("/worker/lease", headers=worker["headers"]).status_code == 200
        db.exec("UPDATE submissions SET lease_until = now() - interval '1 minute' WHERE id=%s", (sid,))
    assert client.post("/worker/lease", headers=worker["headers"]).status_code == 204
    assert client.get(f"/submissions/{sid}", headers=lab["headers"]).json()["worker_state"] == "dead"

def test_verdict_rejected_without_live_lease(client, lab, worker, db):
    pid = _problem(client, lab); sid = _submit(client, lab, pid).json()["submission_id"]
    r = client.post("/worker/verdict", json={"id": sid, "build_verdict": "fail:build", "toolchain": "", "checked_statement": "", "axioms": [], "log": "no lease", "lease_token": "00000000-0000-0000-0000-000000000000"}, headers=worker["headers"])
    assert r.status_code == 409

def test_verdict_rejected_for_stale_lease_token_after_requeue(client, lab, worker, db):
    pid = _problem(client, lab); sid = _submit(client, lab, pid).json()["submission_id"]
    a = client.post("/worker/lease", headers=worker["headers"]).json()  # lease A
    db.exec("UPDATE submissions SET lease_until = now() - interval '1 minute' WHERE id=%s", (sid,))
    b = client.post("/worker/lease", headers=worker["headers"]).json()  # re-queued then leased again as B
    assert a["lease_token"] != b["lease_token"]
    v_stale = {"id": sid, "build_verdict": "pass", "toolchain": "t", "checked_statement": "s", "axioms": [], "log": "l", "lease_token": a["lease_token"]}
    assert client.post("/worker/verdict", json=v_stale, headers=worker["headers"]).status_code == 409
    v_fresh = {**v_stale, "lease_token": b["lease_token"]}
    assert client.post("/worker/verdict", json=v_fresh, headers=worker["headers"]).status_code == 200

def test_verdict_rejected_when_lease_expired_but_not_yet_swept(client, lab, worker, db):
    pid = _problem(client, lab); sid = _submit(client, lab, pid).json()["submission_id"]
    job = client.post("/worker/lease", headers=worker["headers"]).json()
    db.exec("UPDATE submissions SET lease_until = now() - interval '1 minute' WHERE id=%s", (sid,))
    assert db.one("SELECT worker_state FROM submissions WHERE id=%s", (sid,))["worker_state"] == "building"
    v = {"id": sid, "build_verdict": "pass", "toolchain": "t", "checked_statement": "s", "axioms": [], "log": "l", "lease_token": job["lease_token"]}
    r = client.post("/worker/verdict", json=v, headers=worker["headers"])
    assert r.status_code == 409 and r.json()["error"] == "no_live_lease"

def test_heartbeat_feeds_health_and_toolchain(client, worker):
    client.post("/worker/heartbeat", json={"lean": "4.37.0", "mathlib_rev": "v4.37.0-rc1"}, headers=worker["headers"])
    assert client.get("/toolchain").json()["mathlib_rev"] == "v4.37.0-rc1"
    assert client.get("/health").json()["worker_last_seen_s"] is not None

def test_heartbeat_does_not_leak_between_tests(client):
    # the previous test wrote a heartbeat; the db fixture must truncate worker_heartbeat
    assert client.get("/toolchain").json() == {"lean": None, "mathlib_rev": None}
    assert client.get("/health").json()["worker_last_seen_s"] is None

def _lease(client, worker):
    r = client.post("/worker/lease", headers=worker["headers"]); assert r.status_code == 200; return r.json()

def test_fail_class_verdict_drops_unverified_status(client, lab, worker, db):
    pid = _problem(client, lab); sid = _submit(client, lab, pid).json()["submission_id"]
    job = _lease(client, worker)
    v = {"id": sid, "lease_token": job["lease_token"], "build_verdict": "fail:axioms", "toolchain": "t",
         "checked_statement": "", "axioms": ["sorryAx"], "log": "disallowed axioms: ['sorryAx']"}
    assert client.post("/worker/verdict", json=v, headers=worker["headers"]).status_code == 200
    d = client.get(f"/submissions/{sid}", headers=lab["headers"]).json()
    assert d["build_verdict"] == "fail:axioms" and d["archive_state"] is None
    assert client.get(f"/problems/{pid}", headers=lab["headers"]).json()["status"] == "OPEN"
    assert client.get("/submissions", params={"public": 1}, headers=lab["headers"]).json()["submissions"] == []

def test_verdict_rejects_unknown_fail_class(client, lab, worker, db):
    pid = _problem(client, lab); sid = _submit(client, lab, pid).json()["submission_id"]
    job = _lease(client, worker)
    v = {"id": sid, "lease_token": job["lease_token"], "build_verdict": "fail:bogus", "toolchain": "t",
         "checked_statement": "", "axioms": [], "log": ""}
    assert client.post("/worker/verdict", json=v, headers=worker["headers"]).status_code == 422
