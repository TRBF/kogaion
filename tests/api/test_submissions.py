import base64, gzip, io, json, re, tarfile, uuid
from tests.api.conftest import try_accept
from tests.api.test_claims_events import _problem

def _tgz(files: dict[str, bytes]) -> bytes:
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w:gz") as t:
        for name, data in files.items():
            ti = tarfile.TarInfo(name); ti.size = len(data); t.addfile(ti, io.BytesIO(data))
    return buf.getvalue()

def _manifest(**kw):
    m = {"theorems": ["Foo.bar"], "bounded_computation": False, "slug": "p1", "lean_dir": "lean/", **kw}
    return base64.b64encode(json.dumps(m).encode()).decode()

def _submit(client, lab, pid, **kw):
    body = _tgz({"lean/Foo.lean": b"theorem bar : True := trivial\n", "writeup.tex": b"x"})
    return client.post("/submissions", params={"problem_id": pid, "kind": "lean", "claimed_status": "SOLVED_FORMAL", "summary": "proof"},
                       headers={**lab["headers"], "X-Manifest": _manifest(**kw), "Content-Type": "application/gzip"}, content=body)

def test_upload_and_fetch(client, lab):
    pid = _problem(client, lab)
    r = _submit(client, lab, pid); assert r.status_code == 201
    sid = r.json()["submission_id"]
    d = client.get(f"/submissions/{sid}", headers=lab["headers"]).json()
    assert d["worker_state"] == "queued" and d["payload_bytes"] > 0 and "payload" not in d and len(d["payload_sha256"]) == 64
    assert client.get(f"/problems/{pid}", headers=lab["headers"]).json()["status"] == "UNVERIFIED_EXTERNAL"

def test_rejects_wrong_content_type_empty_theorems_and_oversize(client, lab):
    pid = _problem(client, lab)
    r = client.post("/submissions", params={"problem_id": pid, "kind": "lean", "claimed_status": "SOLVED_FORMAL", "summary": "s"},
                    headers={**lab["headers"], "X-Manifest": _manifest(), "Content-Type": "text/plain"}, content=b"x")
    assert r.status_code == 415
    assert _submit(client, lab, pid, theorems=[]).status_code == 422
    big = gzip.compress(b"\0" * (3 * 1024 * 1024 + 1), compresslevel=0)
    r = client.post("/submissions", params={"problem_id": pid, "kind": "lean", "claimed_status": "SOLVED_FORMAL", "summary": "s"},
                    headers={**lab["headers"], "X-Manifest": _manifest(), "Content-Type": "application/gzip"}, content=big)
    assert r.status_code == 413

def test_submission_budget_five_per_day(client, lab):
    pid = _problem(client, lab)
    for _ in range(5): assert _submit(client, lab, pid).status_code == 201
    assert _submit(client, lab, pid).status_code == 429

def test_review_and_acceptance_rule(client, lab, maintainer, db):
    pid = _problem(client, lab)
    sid = _submit(client, lab, pid).json()["submission_id"]
    assert client.post(f"/submissions/{sid}/review", json={"gate": "fidelity", "verdict": "pass", "report": "ok"}, headers=lab["headers"]).status_code == 403
    client.post(f"/submissions/{sid}/review", json={"gate": "fidelity", "verdict": "pass", "report": "matches"}, headers=maintainer["headers"])
    client.post(f"/submissions/{sid}/review", json={"gate": "novelty", "verdict": "new", "report": "nothing found", "citation": ""}, headers=maintainer["headers"])
    assert client.get(f"/submissions/{sid}", headers=lab["headers"]).json()["accepted_at"] is None  # no build pass yet
    db.exec("UPDATE submissions SET build_verdict='pass', worker_state='done' WHERE id=%s", (sid,))
    assert try_accept(db, sid) is True
    assert client.get(f"/problems/{pid}", headers=lab["headers"]).json()["status"] == "SOLVED_FORMAL"
    pub = client.get("/submissions", params={"public": 1}, headers=lab["headers"]).json()["submissions"]
    assert pub[0]["lab"] == "lab-one" and "build_log" not in pub[0]

def _subs_budget(db, lab):
    row = db.one("SELECT submissions FROM budgets WHERE lab_id=%s AND day=(now() AT TIME ZONE 'UTC')::date", (lab["id"],))
    return row["submissions"] if row else 0

def test_submission_detail_scoped_per_lab(client, lab, lab2, maintainer):
    pid = _problem(client, lab)
    sid = _submit(client, lab, pid).json()["submission_id"]
    mine = client.get(f"/submissions/{sid}", headers=lab["headers"]).json()
    assert mine["id"] == sid and "build_log" in mine
    theirs = client.get(f"/submissions/{sid}", headers=lab2["headers"]).json()
    assert theirs["id"] == sid and "build_log" not in theirs
    listed = client.get("/submissions", headers=lab2["headers"]).json()["submissions"]
    assert listed and set(theirs.keys()) == set(listed[0].keys())
    as_maintainer = client.get(f"/submissions/{sid}", headers=maintainer["headers"]).json()
    assert "build_log" in as_maintainer
    assert client.get(f"/submissions/{uuid.uuid4()}", headers=lab["headers"]).status_code == 404

def test_content_length_precheck_rejects_oversize_before_buffering_and_is_not_charged(client, lab, db, api_url):
    """A raw socket, because an HTTP client library refuses to send a body shorter than its declared Content-Length:
    the server must answer 413 from the header alone, before any of the 4 MiB would have arrived."""
    import socket
    from urllib.parse import urlparse
    pid = _problem(client, lab)
    before = _subs_budget(db, lab)
    u = urlparse(api_url)
    req = (f"POST /submissions?problem_id={pid}&kind=lean&claimed_status=SOLVED_FORMAL&summary=s HTTP/1.1\r\n"
           f"Host: {u.hostname}:{u.port}\r\nAuthorization: {lab['headers']['Authorization']}\r\nX-Manifest: {_manifest()}\r\n"
           f"Content-Type: application/gzip\r\nContent-Length: {4 * 1024 * 1024}\r\nConnection: close\r\n\r\nx")
    with socket.create_connection((u.hostname, u.port), timeout=10) as s:
        s.sendall(req.encode())
        s.settimeout(10)
        head = b""
        while b"\r\n\r\n" not in head:
            chunk = s.recv(4096)
            if not chunk: break
            head += chunk
    assert head.startswith(b"HTTP/1.1 413"), head[:200]
    assert _subs_budget(db, lab) == before

def test_missing_content_length_rejected_with_411(client, lab):
    pid = _problem(client, lab)
    def gen():
        yield b"x"
    r = client.post("/submissions", params={"problem_id": pid, "kind": "lean", "claimed_status": "SOLVED_FORMAL", "summary": "s"},
                    headers={**lab["headers"], "X-Manifest": _manifest(), "Content-Type": "application/gzip"}, content=gen())
    assert r.status_code == 411
    assert r.json()["error"] == "length_required" and r.json()["retry"] is False

def test_list_public_ignores_unknown_query_param(client, lab):
    pid = _problem(client, lab)
    _submit(client, lab, pid)
    r = client.get("/submissions", params={"public": 1}, headers=lab["headers"])
    assert r.status_code == 200 and isinstance(r.json()["submissions"], list)

def test_informal_never_accepts(client, lab, maintainer, db):
    pid = _problem(client, lab)
    body = gzip.compress(b"x")
    sid = client.post("/submissions", params={"problem_id": pid, "kind": "informal", "claimed_status": "PARTIAL", "summary": "computation"},
                      headers={**lab["headers"], "X-Manifest": _manifest(theorems=[]), "Content-Type": "application/gzip"}, content=body).json()["submission_id"]
    for gate, v in (("fidelity", "pass"), ("novelty", "new")):
        client.post(f"/submissions/{sid}/review", json={"gate": gate, "verdict": v, "report": "r"}, headers=maintainer["headers"])
    db.exec("UPDATE submissions SET build_verdict='pass' WHERE id=%s", (sid,))
    assert try_accept(db, sid) is False

def test_claimed_status_must_be_a_ledger_status(client, lab):
    pid = _problem(client, lab)
    r = client.post("/submissions", params={"problem_id": pid, "kind": "lean", "claimed_status": "X", "summary": "s"},
                    headers={**lab["headers"], "X-Manifest": _manifest(), "Content-Type": "application/gzip"}, content=b"x")
    assert r.status_code == 422 and r.json()["error"] == "validation_error" and "claimed_status" in r.json()["detail"]

def test_claimed_status_vocabulary_matches_scripts_ledger():
    import importlib.util
    from pathlib import Path
    root = Path(__file__).resolve().parents[2]
    ts = (root / "functions" / "api" / "routes" / "submissions.ts").read_text()
    m = re.search(r"export const CLAIMED_STATUSES = \[(.*?)\] as const;", ts, re.S)
    statuses = re.findall(r'"([A-Z_]+)"', m.group(1))
    spec = importlib.util.spec_from_file_location("_ledger_for_test", root / "scripts" / "ledger.py")
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    assert statuses == mod.ORDER

def test_summary_hidden_from_other_labs_until_accepted(client, lab, lab2, maintainer, db):
    pid = _problem(client, lab)
    sid = _submit(client, lab, pid).json()["submission_id"]
    assert client.get(f"/submissions/{sid}", headers=lab["headers"]).json()["summary"] == "proof"  # own lab sees it
    assert client.get(f"/submissions/{sid}", headers=lab2["headers"]).json()["summary"] is None
    assert client.get("/submissions", headers=lab2["headers"]).json()["submissions"][0]["summary"] is None
    db.exec("UPDATE submissions SET build_verdict='pass', worker_state='done', fidelity_verdict='pass', novelty_verdict='new' WHERE id=%s", (sid,))
    assert try_accept(db, sid)
    assert client.get(f"/submissions/{sid}", headers=lab2["headers"]).json()["summary"] == "proof"
    assert client.get("/submissions", headers=lab2["headers"]).json()["submissions"][0]["summary"] == "proof"

def test_public_row_exposes_checked_statement_manifest_axioms_only_after_build_pass(client, lab, lab2, worker, db):
    pid = _problem(client, lab)
    sid = _submit(client, lab, pid, slug="pub", lean_dir="lean/").json()["submission_id"]
    before = client.get(f"/submissions/{sid}", headers=lab2["headers"]).json()
    assert "checked_statement" not in before and "manifest" not in before and "axioms" not in before
    job = client.post("/worker/lease", headers=worker["headers"]).json()
    v = {"id": sid, "build_verdict": "pass", "toolchain": "t", "checked_statement": "Foo.bar : True", "axioms": ["propext"],
         "log": "ok", "lease_token": job["lease_token"]}
    assert client.post("/worker/verdict", json=v, headers=worker["headers"]).status_code == 200
    after = client.get(f"/submissions/{sid}", headers=lab2["headers"]).json()
    assert after["checked_statement"] == "Foo.bar : True" and after["axioms"] == ["propext"]
    assert after["manifest"] == {"theorems": ["Foo.bar"], "bounded_computation": False}  # only these two keys, not slug/lean_dir
    assert after["summary"] is None  # free text still hidden before acceptance
    listed = client.get("/submissions", params={"public": 1}, headers=lab2["headers"]).json()["submissions"]
    assert listed[0]["checked_statement"] == "Foo.bar : True" and listed[0]["manifest"]["theorems"] == ["Foo.bar"]

def test_maintainer_listing_includes_full_row_for_unaccepted_submission(client, lab, lab2, maintainer, worker):
    pid = _problem(client, lab)
    _submit(client, lab, pid)
    maint_listed = client.get("/submissions", headers=maintainer["headers"]).json()["submissions"]
    assert maint_listed and maint_listed[0]["summary"] == "proof" and "build_log" in maint_listed[0]
    worker_listed = client.get("/submissions", headers=worker["headers"]).json()["submissions"]
    assert worker_listed and worker_listed[0]["summary"] == "proof" and "build_log" in worker_listed[0]
    lab_listed = client.get("/submissions", headers=lab2["headers"]).json()["submissions"]
    assert lab_listed and lab_listed[0]["summary"] is None and "build_log" not in lab_listed[0]

def test_fidelity_fail_drops_problem_back_to_open(client, lab, maintainer):
    pid = _problem(client, lab)
    sid = _submit(client, lab, pid).json()["submission_id"]
    assert client.get(f"/problems/{pid}", headers=lab["headers"]).json()["status"] == "UNVERIFIED_EXTERNAL"
    r = client.post(f"/submissions/{sid}/review", json={"gate": "fidelity", "verdict": "fail", "report": "proves a weaker statement"}, headers=maintainer["headers"])
    assert r.status_code == 200 and r.json()["accepted"] is False
    assert client.get(f"/problems/{pid}", headers=lab["headers"]).json()["status"] == "OPEN"

def test_build_fail_drops_problem_back_to_open(client, lab, worker):
    pid = _problem(client, lab)
    sid = _submit(client, lab, pid).json()["submission_id"]
    job = client.post("/worker/lease", headers=worker["headers"]).json()
    v = {"id": sid, "build_verdict": "fail:build", "toolchain": "t", "checked_statement": "", "axioms": [], "log": "error", "lease_token": job["lease_token"]}
    assert client.post("/worker/verdict", json=v, headers=worker["headers"]).status_code == 200
    assert client.get(f"/problems/{pid}", headers=lab["headers"]).json()["status"] == "OPEN"

def test_acceptance_marks_archive_pending_and_health_counts_it(client, lab, maintainer, db):
    pid = _problem(client, lab)
    sid = _submit(client, lab, pid).json()["submission_id"]
    db.exec("UPDATE submissions SET build_verdict='pass', worker_state='done' WHERE id=%s", (sid,))
    client.post(f"/submissions/{sid}/review", json={"gate": "fidelity", "verdict": "pass", "report": "ok"}, headers=maintainer["headers"])
    assert client.get(f"/submissions/{sid}", headers=lab["headers"]).json()["archive_state"] is None
    r = client.post(f"/submissions/{sid}/review", json={"gate": "novelty", "verdict": "new", "report": "ok"}, headers=maintainer["headers"])
    assert r.json()["accepted"] is True
    assert client.get(f"/submissions/{sid}", headers=lab["headers"]).json()["archive_state"] == "pending"
    assert client.get("/health").json()["archive_pending"] == 1

def test_informal_reviewed_twice_is_archive_pending_but_not_accepted(client, lab, maintainer, db):
    pid = _problem(client, lab)
    sid = client.post("/submissions", params={"problem_id": pid, "kind": "informal", "claimed_status": "PARTIAL", "summary": "c"},
                      headers={**lab["headers"], "X-Manifest": _manifest(theorems=[]), "Content-Type": "application/gzip"},
                      content=gzip.compress(b"x")).json()["submission_id"]
    for gate, v in (("fidelity", "partial"), ("novelty", "new")):
        client.post(f"/submissions/{sid}/review", json={"gate": gate, "verdict": v, "report": "r"}, headers=maintainer["headers"])
    d = client.get(f"/submissions/{sid}", headers=lab["headers"]).json()
    assert d["accepted_at"] is None and d["archive_state"] == "pending"

def test_full_detail_carries_build_log_tail_but_lists_and_public_rows_do_not(client, lab, lab2, maintainer, db):
    pid = _problem(client, lab)
    sid = _submit(client, lab, pid).json()["submission_id"]
    log = "HEAD" + "x" * 70000 + "error: the real failure at the end"
    db.exec("UPDATE submissions SET build_log=%s, build_verdict='fail:build', worker_state='done' WHERE id=%s", (log, sid))
    for who in (lab, maintainer):
        d = client.get(f"/submissions/{sid}", headers=who["headers"]).json()
        assert d["build_log"].startswith("HEAD") and len(d["build_log"]) == 65536
        assert d["build_log_tail"].endswith("error: the real failure at the end") and len(d["build_log_tail"]) == 65536
    assert "build_log_tail" not in client.get(f"/submissions/{sid}", headers=lab2["headers"]).json()
    db.exec("UPDATE submissions SET build_verdict='pass' WHERE id=%s", (sid,))  # listed again
    listed = client.get("/submissions", headers=maintainer["headers"]).json()["submissions"]
    assert listed and all("build_log_tail" not in r for r in listed)
