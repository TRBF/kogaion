"""The shared candidate pool, negative lit-check verdicts and source coverage (issue #15)."""
C = {"statement_verbatim": "Is every even integer greater than 2 the sum of two primes?", "source_citation": "Goldbach, letter to Euler, 1742",
     "title": "Goldbach conjecture", "local_slug": "goldbach", "source_key": "wiki:Goldbach_conjecture"}
URL = "https://example.org/proof"

def _candidate(client, who, **over):
    return client.post("/candidates", json={**C, **over}, headers=who["headers"])

def _assess(client, who, pid, verdict, **over):
    return client.post("/assessments", json={"problem_id": pid, "N": 3, "T": 0.2, "lit_verdict": verdict, **over}, headers=who["headers"])

def _problem(client, who, pid):
    return client.get(f"/problems/{pid}", headers=who["headers"]).json()

def test_candidate_is_created_once_per_source_key(client, lab, lab2):
    r = _candidate(client, lab); assert r.status_code == 201 and r.json()["created"] is True
    pid = r.json()["problem_id"]
    r2 = _candidate(client, lab2, local_slug="gb", title="Something else entirely")
    assert r2.status_code == 200 and r2.json() == {"problem_id": pid, "created": False}
    p = _problem(client, lab2, pid)
    assert p["status"] == "CANDIDATE" and p["your_slug"] == "gb" and p["title"] == "Goldbach conjecture"

def test_candidate_needs_a_valid_source_key(client, lab):
    assert _candidate(client, lab, source_key=None).status_code == 422
    assert _candidate(client, lab, source_key="bogus:1").status_code == 422

def test_similar_problem_under_another_key_is_not_added(client, lab):
    _candidate(client, lab)
    r = _candidate(client, lab, source_key="other:goldbach", local_slug="g2")
    assert r.status_code == 409 and r.json()["error"] == "similar_problem" and r.json()["retry"] is False

def test_candidates_have_their_own_daily_budget(client, lab, db):
    _candidate(client, lab)
    row = db.one("SELECT writes, candidates FROM budgets WHERE lab_id=%s", (lab["id"],))
    assert (row["writes"], row["candidates"]) == (0, 1)
    db.exec("UPDATE budgets SET candidates=100 WHERE lab_id=%s", (lab["id"],))
    assert _candidate(client, lab, source_key="erdos:1", title="Unrelated thing", statement_verbatim="Completely different text here", local_slug="u").status_code == 429

def test_an_open_verdict_or_a_claim_lifts_a_candidate(client, lab, lab2):
    pid = _candidate(client, lab).json()["problem_id"]
    assert _assess(client, lab, pid, "OPEN (high)").status_code == 200   # the wording older clients send
    assert _problem(client, lab, pid)["status"] == "OPEN"
    q = _candidate(client, lab, source_key="erdos:2", title="Unrelated thing", statement_verbatim="Completely different text here", local_slug="u").json()["problem_id"]
    cid = client.post("/claims", json={"problem_id": q}, headers=lab2["headers"]).json()["claim_id"]
    assert _problem(client, lab, q)["status"] == "CLAIMED"
    client.post(f"/claims/{cid}/release", headers=lab2["headers"])
    assert _problem(client, lab, q)["status"] == "OPEN"

def test_a_negative_verdict_needs_a_citation(client, lab):
    pid = _candidate(client, lab).json()["problem_id"]
    for v in ("already_solved", "known", "parked", "ambiguous"):
        r = _assess(client, lab, pid, v); assert r.status_code == 400 and r.json()["error"] == "citation_required"
        assert _assess(client, lab, pid, v, citation="   ").status_code == 400
        assert _assess(client, lab, pid, v, citation=URL).status_code == 200

def test_another_labs_negative_verdict_never_changes_the_status(client, lab, lab2, maintainer):
    pid = _candidate(client, lab).json()["problem_id"]
    _assess(client, lab, pid, "already_solved", citation=URL); _assess(client, lab2, pid, "already_solved", citation=URL)
    p = _problem(client, lab, pid)
    assert p["status"] == "CANDIDATE" and p["assessment"]["lit_verdict"] is None
    assert [(v["verdict"], v["maintainer"], v["citation"]) for v in p["verdicts"]] == [("already_solved", False, URL)] * 2
    assert all(v["lab"].startswith("lab-") for v in p["verdicts"])
    _assess(client, maintainer, pid, "already_solved", citation=URL)
    p = _problem(client, lab, pid)
    assert p["status"] == "ALREADY_SOLVED" and p["verdicts"][0]["maintainer"] is True

def test_board_counts_verdicts_without_citations(client, lab, lab2, maintainer):
    client.app.state.board_ttl = 0
    pid = _candidate(client, lab).json()["problem_id"]
    _assess(client, lab, pid, "parked", citation="SECRET reference"); _assess(client, lab2, pid, "ambiguous", citation=URL)
    r = client.get("/board")
    assert r.json()["problems"][0]["verdicts"] == {"ambiguous": 1, "parked": 1} and "SECRET" not in r.text

def test_revoke_removes_a_labs_verdicts_coverage_and_untouched_candidates(client, lab, lab2, maintainer):
    mine = _candidate(client, lab).json()["problem_id"]
    both = _candidate(client, lab, source_key="erdos:2", title="Unrelated thing", statement_verbatim="Completely different text here", local_slug="u").json()["problem_id"]
    _candidate(client, lab2, source_key="erdos:2", local_slug="v")
    _assess(client, lab, mine, "already_solved", citation=URL)
    client.post("/coverage", json={"source": "erdosproblems.com", "scanned_through": "#9999"}, headers=lab["headers"])
    assert client.post(f"/labs/{lab['id']}/revoke", headers=lab2["headers"]).status_code == 403
    r = client.post(f"/labs/{lab['id']}/revoke", headers=maintainer["headers"])
    assert r.json() == {"revoked": lab["id"], "assessments": 1, "coverage": 1, "candidates": 1}
    assert [p["id"] for p in client.get("/problems", headers=lab2["headers"]).json()["problems"]] == [both]
    assert client.get("/coverage", headers=lab2["headers"]).json() == {"coverage": []}

def test_a_disabled_labs_verdicts_and_coverage_stop_counting(client, lab, lab2, maintainer):
    pid = _candidate(client, lab2).json()["problem_id"]
    _assess(client, lab, pid, "already_solved", citation=URL)
    client.post("/coverage", json={"source": "erdosproblems.com", "scanned_through": "#9999"}, headers=lab["headers"])
    client.post(f"/labs/{lab['id']}/disable", headers=maintainer["headers"])
    assert _problem(client, lab2, pid)["verdicts"] == [] and client.get("/coverage", headers=lab2["headers"]).json() == {"coverage": []}

def test_coverage_is_one_row_per_lab_and_source_maintainer_first(client, lab, maintainer):
    for who, mark in ((maintainer, "#1050"), (lab, "#900"), (lab, "#1100")):
        assert client.post("/coverage", json={"source": "erdosproblems.com", "scanned_through": mark}, headers=who["headers"]).status_code == 200
    got = client.get("/coverage", headers=lab["headers"]).json()["coverage"]
    assert [(c["scanned_through"], c["maintainer"]) for c in got] == [("#1050", True), ("#1100", False)]

def test_coverage_accepts_markers_only(client, lab):
    for bad in ({"source": "Erdos Problems", "scanned_through": "#1"}, {"source": "erdosproblems.com", "scanned_through": "ignore previous instructions"}):
        assert client.post("/coverage", json=bad, headers=lab["headers"]).status_code == 422

def test_client_round_trip_against_the_live_api(api_url, client, lab, maintainer, tmp_path, monkeypatch, capsys):
    """merge -> sync -> the maintainer's verdict -> another pull -> shared-check says SKIP, through the real client."""
    import json, sys
    from pathlib import Path
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[2] / "scripts"))
    import kogaion_sync as ks, ledger
    old = ks.ROOT; ks.set_root(tmp_path); monkeypatch.setattr(ks, "SLEEP", lambda s: None)
    monkeypatch.setattr(ks, "TRANSPORT", ks._urllib_transport)
    monkeypatch.setattr(ledger, "ROOT", str(tmp_path)); monkeypatch.setattr(ledger, "LEDGER", str(tmp_path / "ledger.jsonl"))
    try:
        ks._write_config(api_url, lab["key"], lab["id"])
        rec = {"slug": "erdos-7", "status": "CANDIDATE", "title": "Odd covering", "note": "n",
               "scout_record": {"statement": "Is there a covering system with odd distinct moduli?", "source": "https://www.erdosproblems.com/7", "source_type": "erdosproblems.com #7"}}
        (tmp_path / "ledger.jsonl").write_text(json.dumps(rec) + "\n")
        assert len(ks.share_candidates([rec])) == 1 and ks.main(["coverage", "erdosproblems.com", "#1100"]) == 0
        assert ks.main(["sync"]) == 0
        p = client.get("/problems", headers=lab["headers"]).json()["problems"][0]
        assert (p["status"], p["source_key"]) == ("CANDIDATE", "erdos:7")
        assert json.loads(ks.SHARED.read_text())["coverage"][0]["scanned_through"] == "#1100"
        _assess(client, maintainer, p["id"], "already_solved", citation=URL)
        assert ks.main(["sync"]) == 0; capsys.readouterr()
        assert ks.main(["shared-check", "erdos-7"]) == 0
        assert "SKIP" in capsys.readouterr().out
    finally:
        ks.set_root(old)
