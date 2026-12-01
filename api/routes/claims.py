from fastapi import APIRouter, Request
from pydantic import BaseModel
from ..auth import require_role, charge, LIVE_CLAIMS
from ..errors import ApiError
router = APIRouter()

class Claim(BaseModel):
    problem_id: str

@router.post("/claims")
def claim(body: Claim, request: Request, me=require_role("lab", "maintainer")):
    db = request.app.state.db
    if not db.one("SELECT 1 AS x FROM problems WHERE id=%s", (body.problem_id,)):
        raise ApiError(404, "not_found", "problem")
    live = db.one("SELECT id FROM live_claims WHERE problem_id=%s AND lab_id=%s", (body.problem_id, me["id"]))
    if live:
        return {"claim_id": str(live["id"])}
    n = db.one("SELECT count(*) AS n FROM live_claims WHERE lab_id=%s", (me["id"],))["n"]
    if n >= LIVE_CLAIMS:
        raise ApiError(429, "claim_limit", f"at most {LIVE_CLAIMS} live claims; release one or let one expire", retry=False)
    charge(db, me["id"], "writes")
    row = db.one("INSERT INTO claims(problem_id, lab_id) VALUES (%s,%s) RETURNING id", (body.problem_id, me["id"]))
    return {"claim_id": str(row["id"])}

@router.post("/claims/{cid}/release")
def release(cid: str, request: Request, me=require_role("lab", "maintainer")):
    n = request.app.state.db.exec("UPDATE claims SET released_at=now() WHERE id=%s AND lab_id=%s AND released_at IS NULL", (cid, me["id"]))
    if n == 0:
        raise ApiError(404, "not_found", "claim not found, not yours, or already released")
    return {"released": cid}
