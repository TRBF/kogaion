from .conftest import gh

def test_register_returns_key_once_and_requires_licence_and_github(client, db):
    r = client.post("/labs", json={"name": "alpha", "accept_licence": True, "github_token": gh(1001, "alpha-dev")})
    assert r.status_code == 201 and r.json()["key"] and r.json()["lab_id"]
    row = db.one("SELECT github_id, github_login, github_avatar, github_linked_at FROM labs WHERE id=%s", (r.json()["lab_id"],))
    assert row["github_id"] == 1001 and row["github_login"] == "alpha-dev" and row["github_avatar"].endswith("/u/1001?v=4") and row["github_linked_at"]
    r2 = client.post("/labs", json={"name": "beta", "accept_licence": False, "github_token": gh(1, "b")})
    assert r2.status_code == 400 and r2.json()["error"] == "licence_required"
    r3 = client.post("/labs", json={"name": "gamma", "accept_licence": True})
    assert r3.status_code == 400 and r3.json()["error"] == "github_required"
    r4 = client.post("/labs", json={"name": "delta", "accept_licence": True, "github_token": "gho_notastub"})
    assert r4.status_code == 400 and r4.json()["error"] == "github_token_invalid" and r4.json()["retry"] is False

def test_registration_rate_limited_per_ip(client):
    for i in range(3):
        assert client.post("/labs", json={"name": f"l{i}", "accept_licence": True, "github_token": gh(i + 1, f"l{i}")}).status_code == 201
    r = client.post("/labs", json={"name": "l4", "accept_licence": True, "github_token": gh(9, "l4")})
    assert r.status_code == 429 and r.json()["retry"] is True and "retry_after" in r.json()

def test_bad_github_token_still_spends_a_registration(client):
    for _ in range(3):
        assert client.post("/labs", json={"name": "x", "accept_licence": True, "github_token": "bad"}).status_code == 400
    assert client.post("/labs", json={"name": "x", "accept_licence": True, "github_token": gh(1, "x")}).status_code == 429

def test_link_github_updates_the_caller_and_charges_writes(client, db, lab, worker):
    r = client.post("/labs/github/link", json={"github_token": gh(77, "seven")}, headers=lab["headers"])
    assert r.status_code == 200 and r.json() == {"lab_id": lab["id"], "github_login": "seven"}
    row = db.one("SELECT github_id, github_login FROM labs WHERE id=%s", (lab["id"],))
    assert row["github_id"] == 77 and row["github_login"] == "seven"
    assert db.one("SELECT writes FROM budgets WHERE lab_id=%s", (lab["id"],))["writes"] == 1
    r2 = client.post("/labs/github/link", json={"github_token": gh(78, "eight")}, headers=lab["headers"])   # re-link overwrites
    assert r2.status_code == 200 and db.one("SELECT github_login FROM labs WHERE id=%s", (lab["id"],))["github_login"] == "eight"
    assert client.post("/labs/github/link", json={"github_token": "bad"}, headers=lab["headers"]).json()["error"] == "github_token_invalid"
    assert client.post("/labs/github/link", json={"github_token": gh(1, "w")}, headers=worker["headers"]).status_code == 403
    assert client.post("/labs/github/link", json={"github_token": gh(1, "w")}).status_code == 401

def test_bad_key_rejected_and_rotate_invalidates_old(client, lab):
    assert client.get("/problems", headers={"Authorization": "Bearer nope"}).status_code == 401
    r = client.post("/labs/rotate", headers=lab["headers"])
    assert r.status_code == 200
    assert client.get("/problems", headers=lab["headers"]).status_code == 401
    assert client.get("/problems", headers={"Authorization": f"Bearer {r.json()['key']}"}).status_code == 200

def test_maintainer_can_disable_lab(client, maintainer, lab):
    r = client.post(f"/labs/{lab['id']}/disable", headers=maintainer["headers"])
    assert r.status_code == 200
    assert client.get("/problems", headers=lab["headers"]).status_code == 401
    assert client.post(f"/labs/{lab['id']}/disable", headers=lab["headers"]).status_code == 403

def test_health_and_toolchain_public(client):
    assert client.get("/health").json()["db"] == "ok"
    assert client.get("/toolchain").status_code == 200
