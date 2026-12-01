from tests.api.test_claims_events import _problem

def test_problem_list_includes_live_claims(client, lab, lab2):
    pid = _problem(client, lab)
    assert client.post("/claims", json={"problem_id": pid}, headers=lab2["headers"]).status_code in (200, 201)
    rows = client.get("/problems", headers=lab["headers"]).json()["problems"]
    p = next(r for r in rows if r["id"] == pid)
    assert p["live_claims"] == 1 and len(p["claims"]) == 1
    assert p["claims"][0]["lab"].startswith("lab-") and len(p["claims"][0]["lab"]) == 10 and p["claims"][0]["since"]
    detail = client.get(f"/problems/{pid}", headers=lab["headers"]).json()
    assert detail["claims"] == p["claims"]

def test_problem_list_claims_only_on_their_problem(client, lab, lab2):
    claimed, other = _problem(client, lab, "cl1"), _problem(client, lab, "cl2")
    client.post("/claims", json={"problem_id": claimed}, headers=lab2["headers"])
    rows = {r["id"]: r for r in client.get("/problems", headers=lab["headers"]).json()["problems"]}
    assert len(rows[claimed]["claims"]) == 1 and rows[other]["claims"] == [] and rows[other]["live_claims"] == 0
