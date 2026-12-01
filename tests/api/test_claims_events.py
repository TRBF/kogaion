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
    assert client.post("/events", json={"id": str(uuid.uuid4()), "problem_id": pid, "kind": "status_change", "text": "x"}, headers=lab["headers"]).status_code == 422
    assert client.post("/events", json={"id": str(uuid.uuid4()), "problem_id": pid, "kind": "note", "text": "x" * 5000}, headers=lab["headers"]).status_code == 422
