import base64, json
from fastapi import APIRouter, BackgroundTasks, Request, Response
from pydantic import BaseModel, Field
from ..auth import require_role
from ..errors import ApiError
from .submissions import try_accept, archive_after_gate
router = APIRouter()
LEASE_MINUTES, MAX_LEASES = 45, 3
BUILD_VERDICT = r"^(pass|fail:(build|checker|missing_theorem|axioms|timeout|oom|payload))$"

class Heartbeat(BaseModel):
    lean: str = Field(max_length=80)
    mathlib_rev: str = Field(max_length=120)

class Verdict(BaseModel):
    id: str
    lease_token: str
    build_verdict: str = Field(pattern=BUILD_VERDICT)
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
    row = db.one(f"""UPDATE submissions SET worker_state='building', lease_until=now() + interval '{LEASE_MINUTES} minutes',
                     lease_count=lease_count+1, lease_token=gen_random_uuid()
                     WHERE id = (SELECT id FROM submissions WHERE worker_state='queued' AND kind='lean' AND payload IS NOT NULL
                                 ORDER BY created_at LIMIT 1 FOR UPDATE SKIP LOCKED)
                     RETURNING id, problem_id, manifest, payload, payload_sha256, lease_until, lease_token""")
    if not row:
        return Response(status_code=204)
    return {"id": str(row["id"]), "problem_id": str(row["problem_id"]), "manifest": row["manifest"],
            "payload_b64": base64.b64encode(bytes(row["payload"])).decode(), "payload_sha256": row["payload_sha256"],
            "lease_until": row["lease_until"].isoformat(), "lease_token": str(row["lease_token"])}

@router.post("/worker/heartbeat")
def heartbeat(body: Heartbeat, request: Request, me=require_role("worker")):
    request.app.state.db.exec("""INSERT INTO worker_heartbeat(id, lean, mathlib_rev, seen_at) VALUES (1,%s,%s,now())
                                 ON CONFLICT (id) DO UPDATE SET lean=EXCLUDED.lean, mathlib_rev=EXCLUDED.mathlib_rev, seen_at=now()""",
                              (body.lean, body.mathlib_rev))
    return {"ok": True}

@router.post("/worker/verdict")
def verdict(body: Verdict, request: Request, background: BackgroundTasks, me=require_role("worker")):
    db = request.app.state.db
    cur = db.one("""SELECT worker_state, build_verdict, lease_token, (lease_until > now()) AS live
                    FROM submissions WHERE id=%s""", (body.id,))
    if not cur:
        raise ApiError(404, "not_found", "submission")
    token_ok = cur["lease_token"] is not None and str(cur["lease_token"]) == body.lease_token
    if cur["worker_state"] == "done" and cur["build_verdict"] == body.build_verdict and token_ok:
        return {"ok": True, "accepted": False}
    if cur["worker_state"] != "building" or not cur["live"] or not token_ok:
        raise ApiError(409, "no_live_lease", "verdict only accepted while the lease is live")
    db.exec("""UPDATE submissions SET worker_state='done', build_verdict=%s, toolchain=%s, checked_statement=%s, axioms=%s::jsonb,
               build_log=%s, lease_until=NULL WHERE id=%s""",
            (body.build_verdict, body.toolchain, body.checked_statement, json.dumps(body.axioms), body.log, body.id))
    accepted = try_accept(db, body.id)   # maintainers may have recorded both gates before the build finished
    if accepted:
        archive_after_gate(db, body.id, request, background)
    return {"ok": True, "accepted": accepted}
