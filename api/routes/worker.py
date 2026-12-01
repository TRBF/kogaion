import base64, json
from typing import Literal
from fastapi import APIRouter, Request, Response
from pydantic import BaseModel, Field
from ..auth import require_role
from ..errors import ApiError
from .submissions import try_accept
router = APIRouter()
LEASE_MINUTES, MAX_LEASES = 45, 3

class Heartbeat(BaseModel):
    lean: str = Field(max_length=80)
    mathlib_rev: str = Field(max_length=120)

class Verdict(BaseModel):
    id: str
    build_verdict: Literal["pass", "fail"]
    toolchain: str = Field(max_length=200)
    checked_statement: str = Field(max_length=65536)
    axioms: list[str]
    log: str = Field(max_length=1_000_000)

def _expire(db):
    db.exec("""UPDATE submissions SET worker_state = CASE WHEN lease_count >= %s THEN 'dead' ELSE 'queued' END, lease_until=NULL
               WHERE worker_state='building' AND lease_until < now()""", (MAX_LEASES,))

@router.post("/worker/lease")
def lease(request: Request, me=require_role("worker")):
    db = request.app.state.db
    _expire(db)
    row = db.one(f"""UPDATE submissions SET worker_state='building', lease_until=now() + interval '{LEASE_MINUTES} minutes', lease_count=lease_count+1
                     WHERE id = (SELECT id FROM submissions WHERE worker_state='queued' AND kind='lean' AND payload IS NOT NULL
                                 ORDER BY created_at LIMIT 1 FOR UPDATE SKIP LOCKED)
                     RETURNING id, problem_id, manifest, payload, payload_sha256, lease_until""")
    if not row:
        return Response(status_code=204)
    return {"id": str(row["id"]), "problem_id": str(row["problem_id"]), "manifest": row["manifest"],
            "payload_b64": base64.b64encode(bytes(row["payload"])).decode(), "payload_sha256": row["payload_sha256"],
            "lease_until": row["lease_until"].isoformat()}

@router.post("/worker/heartbeat")
def heartbeat(body: Heartbeat, request: Request, me=require_role("worker")):
    request.app.state.db.exec("""INSERT INTO worker_heartbeat(id, lean, mathlib_rev, seen_at) VALUES (1,%s,%s,now())
                                 ON CONFLICT (id) DO UPDATE SET lean=EXCLUDED.lean, mathlib_rev=EXCLUDED.mathlib_rev, seen_at=now()""",
                              (body.lean, body.mathlib_rev))
    return {"ok": True}

@router.post("/worker/verdict")
def verdict(body: Verdict, request: Request, me=require_role("worker")):
    db = request.app.state.db
    cur = db.one("SELECT worker_state, lease_until, build_verdict FROM submissions WHERE id=%s", (body.id,))
    if not cur:
        raise ApiError(404, "not_found", "submission")
    if cur["worker_state"] == "done" and cur["build_verdict"] == body.build_verdict:
        return {"ok": True, "accepted": False}
    if cur["worker_state"] != "building" or cur["lease_until"] is None or cur["lease_until"].timestamp() < __import__("time").time():
        raise ApiError(409, "no_live_lease", "verdict only accepted while the lease is live")
    db.exec("""UPDATE submissions SET worker_state='done', build_verdict=%s, toolchain=%s, checked_statement=%s, axioms=%s::jsonb,
               build_log=%s, lease_until=NULL WHERE id=%s""",
            (body.build_verdict, body.toolchain, body.checked_statement, json.dumps(body.axioms), body.log, body.id))
    return {"ok": True, "accepted": try_accept(db, body.id)}
