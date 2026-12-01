P = {"statement_verbatim": "Is every even integer greater than 2 the sum of two primes?",
     "source_citation": "Goldbach, letter to Euler, 1742", "title": "Goldbach conjecture",
     "local_slug": "goldbach", "source_key": "wiki:Goldbach_conjecture"}

def test_create_then_same_source_key_returns_existing(client, lab, lab2):
    r = client.post("/problems", json=P, headers=lab["headers"]); assert r.status_code == 201 and r.json()["created"]
    pid = r.json()["problem_id"]
    r2 = client.post("/problems", json={**P, "local_slug": "gb"}, headers=lab2["headers"])
    assert r2.status_code == 200 and r2.json() == {"problem_id": pid, "created": False}
    d = client.get(f"/problems/{pid}", headers=lab2["headers"]).json()
    assert d["status"] == "OPEN" and d["your_slug"] == "gb"

def test_similar_title_is_409_until_confirmed_or_picked(client, lab):
    pid = client.post("/problems", json=P, headers=lab["headers"]).json()["problem_id"]
    q = {**P, "source_key": None, "title": "The Goldbach conjecture", "local_slug": "gb2"}
    r = client.post("/problems", json=q, headers=lab["headers"])
    assert r.status_code == 409 and r.json()["possible_duplicates"][0]["id"] == pid
    assert client.post("/problems", json={**q, "pick": pid}, headers=lab["headers"]).json()["problem_id"] == pid
    r3 = client.post("/problems", json={**q, "local_slug": "gb3", "confirm_new": True}, headers=lab["headers"])
    assert r3.status_code == 201 and r3.json()["problem_id"] != pid

def test_bad_source_key_rejected(client, lab):
    r = client.post("/problems", json={**P, "source_key": "bogus:1"}, headers=lab["headers"])
    assert r.status_code == 400 and r.json()["error"] == "invalid_source_key"

def test_assessment_upsert_and_listing_shows_maintainer_row_else_median(client, lab, lab2, maintainer):
    pid = client.post("/problems", json=P, headers=lab["headers"]).json()["problem_id"]
    for who, n, t in ((lab, 3, 0.2), (lab2, 5, 0.4)):
        assert client.post("/assessments", json={"problem_id": pid, "N": n, "T": t, "lit_verdict": "open", "local_status": "OPEN"}, headers=who["headers"]).status_code == 200
    d = client.get("/problems", headers=lab["headers"]).json()["problems"][0]
    assert d["assessment"] == {"N": 4.0, "T": 0.3, "labs": 2, "lit_verdict": None, "maintainer": False}
    client.post("/assessments", json={"problem_id": pid, "N": 2, "T": 0.1, "lit_verdict": "already_solved", "local_status": "ALREADY_SOLVED"}, headers=maintainer["headers"])
    d = client.get("/problems", headers=lab["headers"]).json()["problems"][0]
    assert d["assessment"]["maintainer"] is True and d["status"] == "ALREADY_SOLVED"

def test_writes_count_against_budget(client, lab, db):
    client.post("/problems", json=P, headers=lab["headers"])
    assert db.one("SELECT writes FROM budgets WHERE lab_id=%s", (lab["id"],))["writes"] == 1

def test_pick_unknown_problem_is_404(client, lab):
    import uuid
    r = client.post("/problems", json={**P, "pick": str(uuid.uuid4())}, headers=lab["headers"])
    assert r.status_code == 404 and r.json()["error"] == "not_found"

def test_rejected_requests_do_not_consume_budget(client, lab, db):
    r_bad_key = client.post("/problems", json={**P, "source_key": "bogus:1"}, headers=lab["headers"])
    assert r_bad_key.status_code == 400

    import uuid
    r_unknown_pick = client.post("/problems", json={**P, "pick": str(uuid.uuid4())}, headers=lab["headers"])
    assert r_unknown_pick.status_code == 404

    r_create = client.post("/problems", json=P, headers=lab["headers"])
    assert r_create.status_code == 201

    q = {**P, "source_key": None, "title": "The Goldbach conjecture", "local_slug": "gb2"}
    r_dup = client.post("/problems", json=q, headers=lab["headers"])
    assert r_dup.status_code == 409

    assert db.one("SELECT writes FROM budgets WHERE lab_id=%s", (lab["id"],))["writes"] == 1
