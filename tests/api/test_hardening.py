import asyncio, json, logging, uuid
import gzip
import psycopg
from tests.api.test_claims_events import _problem, _writes
from tests.api.test_submissions import _submit, _manifest

# ---- malformed ids and timestamps are the caller's fault: 400 invalid_id, never 500

def test_malformed_problem_id_in_path_is_400(client, lab):
    r = client.get("/problems/not-a-uuid", headers=lab["headers"])
    assert r.status_code == 400 and r.json()["error"] == "invalid_id" and r.json()["retry"] is False

def test_malformed_problem_id_in_body_is_400(client, lab):
    r = client.post("/claims", json={"problem_id": "x"}, headers=lab["headers"])
    assert r.status_code == 400 and r.json()["error"] == "invalid_id"

def test_garbage_since_is_400(client, lab):
    r = client.get("/problems", params={"since": "garbage"}, headers=lab["headers"])
    assert r.status_code == 400 and r.json()["error"] == "invalid_id"

def test_malformed_problem_id_detail_is_fixed_string(client, lab):
    r = client.get("/problems/not-a-uuid", headers=lab["headers"])
    assert r.json()["detail"] == "malformed id or timestamp"

def test_data_error_handler_fixed_detail_and_logs_warning(caplog):
    from api.errors import data_error_handler
    exc = psycopg.errors.InvalidTextRepresentation('invalid input syntax for type uuid: "x"')
    with caplog.at_level(logging.WARNING, logger="api.errors"):
        resp = asyncio.run(data_error_handler(None, exc))
    assert resp.status_code == 400
    body = json.loads(resp.body)
    assert body == {"error": "invalid_id", "detail": "malformed id or timestamp", "retry": False}
    assert any(r.levelno == logging.WARNING for r in caplog.records)

def test_data_error_handler_registered_only_for_narrow_subtypes():
    from api.app import create_app
    app = create_app(dsn="postgresql://unused/db", db=object())
    handlers = app.exception_handlers
    assert psycopg.errors.InvalidTextRepresentation in handlers
    assert psycopg.errors.InvalidDatetimeFormat in handlers
    assert psycopg.DataError not in handlers

# ---- registration rate limit keys on the rightmost X-Forwarded-For hop (the one our ingress appended)

def test_registration_limit_uses_rightmost_forwarded_for(client):
    for i in range(3):
        r = client.post("/labs", json={"name": f"l{i}", "accept_licence": True}, headers={"X-Forwarded-For": "1.1.1.1, 10.0.0.9"})
        assert r.status_code == 201
    spoofed = client.post("/labs", json={"name": "l3", "accept_licence": True}, headers={"X-Forwarded-For": "2.2.2.2, 10.0.0.9"})
    assert spoofed.status_code == 429  # a different leftmost entry is attacker-controlled and ignored
    other = client.post("/labs", json={"name": "l4", "accept_licence": True}, headers={"X-Forwarded-For": "1.1.1.1, 10.0.0.10"})
    assert other.status_code == 201

# ---- /health counts only Lean submissions (the only kind the worker ever leases)

def test_health_queue_counts_only_lean(client, lab):
    pid = _problem(client, lab)
    r = client.post("/submissions", params={"problem_id": pid, "kind": "informal", "claimed_status": "PARTIAL", "summary": "s"},
                    headers={**lab["headers"], "X-Manifest": _manifest(theorems=[]), "Content-Type": "application/gzip"}, content=gzip.compress(b"x"))
    assert r.status_code == 201
    assert client.get("/health").json()["queue_depth"] == 0
    assert _submit(client, lab, pid).status_code == 201
    h = client.get("/health").json()
    assert h["queue_depth"] == 1 and h["oldest_queued_age_s"] >= 0

# ---- JSON bodies are capped at 256 KiB everywhere except the submission upload

def test_oversize_json_body_is_413_and_not_charged(client, lab, db):
    pid = _problem(client, lab)
    before = _writes(db, lab)
    body = json.dumps({"id": str(uuid.uuid4()), "problem_id": pid, "kind": "note", "text": "x", "payload": {"blob": "y" * 300_000}})
    r = client.post("/events", content=body, headers={**lab["headers"], "Content-Type": "application/json"})
    assert r.status_code == 413 and r.json()["error"] == "payload_too_large" and r.json()["retry"] is False
    assert _writes(db, lab) == before

def test_chunked_json_body_without_length_is_413(client, lab):
    pid = _problem(client, lab)
    def gen():
        yield json.dumps({"problem_id": pid}).encode()
    r = client.post("/claims", content=gen(), headers={**lab["headers"], "Content-Type": "application/json"})
    assert r.status_code == 413 and r.json()["error"] == "payload_too_large"

# ---- the upload handler does its database work off the event loop

# ---- /worker/verdict gets a larger body cap (1.25 MiB) to carry large Lean build logs

def test_worker_verdict_with_900k_log_succeeds(client, lab, worker):
    pid = _problem(client, lab)
    sid = _submit(client, lab, pid).json()["submission_id"]
    job = client.post("/worker/lease", headers=worker["headers"]).json()
    v = {"id": sid, "build_verdict": "pass", "toolchain": "t", "checked_statement": "s", "axioms": [],
         "log": "x" * 900_000, "lease_token": job["lease_token"]}
    r = client.post("/worker/verdict", json=v, headers=worker["headers"])
    assert r.status_code == 200

def test_worker_verdict_over_1_25mib_is_413(client, worker):
    r = client.post("/worker/verdict", content=b"{" + b"x" * (1_310_720 + 1),
                    headers={**worker["headers"], "Content-Type": "application/json"})
    assert r.status_code == 413 and r.json()["error"] == "payload_too_large"

def test_upload_runs_db_work_in_threadpool(client, lab, monkeypatch):
    import api.routes.submissions as subs
    seen = []
    real = subs.run_in_threadpool
    async def spy(fn, *a, **kw):
        seen.append(fn.__name__); return await real(fn, *a, **kw)
    monkeypatch.setattr(subs, "run_in_threadpool", spy)
    pid = _problem(client, lab)
    assert _submit(client, lab, pid).status_code == 201
    assert seen == ["_store_submission"]
