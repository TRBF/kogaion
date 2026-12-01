import uuid
from tests.api.test_problems import P

def _problem(client, lab, slug="p1", title=None):
    # confirm_new=True: these fixtures all reuse P's statement_verbatim, so the
    # fuzzy-duplicate check in problems.py (similarity on statement text) would
    # otherwise 409 every problem after the first regardless of title/source_key.
    body = {**P, "local_slug": slug, "source_key": f"other:{slug}", "title": title or f"Problem {slug}", "confirm_new": True}
    return client.post("/problems", json=body, headers=lab["headers"]).json()["problem_id"]

def test_claim_is_idempotent_and_shows_in_status(client, lab):
    pid = _problem(client, lab)
    a = client.post("/claims", json={"problem_id": pid}, headers=lab["headers"]).json()["claim_id"]
    b = client.post("/claims", json={"problem_id": pid}, headers=lab["headers"]).json()["claim_id"]
    assert a == b
    assert client.get(f"/problems/{pid}", headers=lab["headers"]).json()["status"] == "CLAIMED"
    assert client.post(f"/claims/{a}/release", headers=lab["headers"]).status_code == 200
    assert client.get(f"/problems/{pid}", headers=lab["headers"]).json()["status"] == "OPEN"

def test_at_most_five_live_claims(client, lab):
    for i in range(5):
        client.post("/claims", json={"problem_id": _problem(client, lab, f"c{i}")}, headers=lab["headers"])
    r = client.post("/claims", json={"problem_id": _problem(client, lab, "c5")}, headers=lab["headers"])
    assert r.status_code == 429 and r.json()["error"] == "claim_limit"

def test_claim_expires_after_72h_without_rounds(client, lab, db):
    pid = _problem(client, lab)
    cid = client.post("/claims", json={"problem_id": pid}, headers=lab["headers"]).json()["claim_id"]
    db.exec("UPDATE claims SET last_round_at = now() - interval '73 hours' WHERE id=%s", (cid,))
    assert client.get(f"/problems/{pid}", headers=lab["headers"]).json()["status"] == "OPEN"
    ev = {"id": str(uuid.uuid4()), "problem_id": pid, "kind": "round_done", "text": "round 1", "payload": {"solvers": 3}}
    client.post("/events", json=ev, headers=lab["headers"])
    assert client.get(f"/problems/{pid}", headers=lab["headers"]).json()["status"] == "CLAIMED"

def test_event_idempotent_by_id_and_stalled_status(client, lab):
    pid = _problem(client, lab)
    eid = str(uuid.uuid4())
    r1 = client.post("/events", json={"id": eid, "problem_id": pid, "kind": "lemma", "text": "x"}, headers=lab["headers"])
    r2 = client.post("/events", json={"id": eid, "problem_id": pid, "kind": "lemma", "text": "x"}, headers=lab["headers"])
    assert r1.status_code == 201 and r2.status_code == 200 and r2.json()["created"] is False
    client.post("/events", json={"id": str(uuid.uuid4()), "problem_id": pid, "kind": "stalled", "text": "two solvers hit the same wall"}, headers=lab["headers"])
    assert client.get(f"/problems/{pid}", headers=lab["headers"]).json()["status"] == "STALLED"

def test_event_rejects_bad_kind_and_long_text(client, lab):
    pid = _problem(client, lab)
    r1 = client.post("/events", json={"id": str(uuid.uuid4()), "problem_id": pid, "kind": "status_change", "text": "x"}, headers=lab["headers"])
    assert r1.status_code == 422
    b1 = r1.json()
    assert b1["error"] == "validation_error" and b1["retry"] is False and "kind" in b1["detail"]
    r2 = client.post("/events", json={"id": str(uuid.uuid4()), "problem_id": pid, "kind": "note", "text": "x" * 5000}, headers=lab["headers"])
    assert r2.status_code == 422
    b2 = r2.json()
    assert b2["error"] == "validation_error" and b2["retry"] is False

def _writes(db, lab):
    row = db.one("SELECT writes FROM budgets WHERE lab_id=%s AND day=(now() AT TIME ZONE 'UTC')::date", (lab["id"],))
    return row["writes"] if row else 0

def test_event_oversize_payload_is_422_and_not_charged(client, lab, db):
    pid = _problem(client, lab)
    before = _writes(db, lab)
    payload = {f"k{i}": i for i in range(1200)}
    r = client.post("/events", json={"id": str(uuid.uuid4()), "problem_id": pid, "kind": "note", "text": "x", "payload": payload}, headers=lab["headers"])
    assert r.status_code == 422 and r.json()["error"] == "payload_too_large"
    assert _writes(db, lab) == before

def test_releasing_another_labs_claim_is_404_and_claim_stays_live(client, lab, lab2):
    pid = _problem(client, lab)
    cid = client.post("/claims", json={"problem_id": pid}, headers=lab["headers"]).json()["claim_id"]
    r = client.post(f"/claims/{cid}/release", headers=lab2["headers"])
    assert r.status_code == 404 and r.json()["error"] == "not_found"
    assert client.get(f"/problems/{pid}", headers=lab["headers"]).json()["status"] == "CLAIMED"
