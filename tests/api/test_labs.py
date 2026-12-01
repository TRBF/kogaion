def test_register_returns_key_once_and_requires_licence(client):
    r = client.post("/labs", json={"name": "alpha", "accept_licence": True})
    assert r.status_code == 201 and r.json()["key"] and r.json()["lab_id"]
    r2 = client.post("/labs", json={"name": "beta", "accept_licence": False})
    assert r2.status_code == 400 and r2.json()["error"] == "licence_required"

def test_registration_rate_limited_per_ip(client):
    for i in range(3):
        assert client.post("/labs", json={"name": f"l{i}", "accept_licence": True}).status_code == 201
    r = client.post("/labs", json={"name": "l4", "accept_licence": True})
    assert r.status_code == 429 and r.json()["retry"] is True and "retry_after" in r.json()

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
