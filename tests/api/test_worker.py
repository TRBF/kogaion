import base64
from tests.api.test_claims_events import _problem
from tests.api.test_submissions import _submit

def test_lease_verdict_and_acceptance(client, lab, worker, maintainer, db):
    pid = _problem(client, lab); sid = _submit(client, lab, pid).json()["submission_id"]
    assert client.post("/worker/lease", headers=lab["headers"]).status_code == 403
    r = client.post("/worker/lease", headers=worker["headers"]); assert r.status_code == 200
    job = r.json(); assert job["id"] == sid and base64.b64decode(job["payload_b64"])
    assert client.post("/worker/lease", headers=worker["headers"]).status_code == 204
    v = {"id": sid, "build_verdict": "pass", "toolchain": "lean 4.37.0 / mathlib abc", "checked_statement": "Foo.bar : True",
         "axioms": ["propext"], "log": "ok"}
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
    r = client.post("/worker/verdict", json={"id": sid, "build_verdict": "fail", "toolchain": "", "checked_statement": "", "axioms": [], "log": "no lease"}, headers=worker["headers"])
    assert r.status_code == 409

def test_heartbeat_feeds_health_and_toolchain(client, worker):
    client.post("/worker/heartbeat", json={"lean": "4.37.0", "mathlib_rev": "v4.37.0-rc1"}, headers=worker["headers"])
    assert client.get("/toolchain").json()["mathlib_rev"] == "v4.37.0-rc1"
    assert client.get("/health").json()["worker_last_seen_s"] is not None
