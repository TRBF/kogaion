from typing import Any, Literal, Optional
from datetime import datetime
from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
import json
from ..auth import require_role, charge
from ..errors import ApiError
router = APIRouter()

class Event(BaseModel):
    id: str
    problem_id: str
    kind: Literal["round_done", "lemma", "compute_range", "stalled", "note"]
    text: str = Field(min_length=1, max_length=4096)
    payload: Optional[dict[str, Any]] = None
    client_time: Optional[datetime] = None

@router.post("/events")
def post_event(body: Event, request: Request, me=require_role("lab", "maintainer")):
    db = request.app.state.db
    ex = db.one("SELECT id FROM events WHERE id=%s", (body.id,))
    if ex:
        return {"event_id": body.id, "created": False}
    if not db.one("SELECT 1 AS x FROM problems WHERE id=%s", (body.problem_id,)):
        raise ApiError(404, "not_found", "problem")
    payload = json.dumps(body.payload) if body.payload is not None else None
    if payload is not None:
        n = db.one("SELECT pg_column_size(%s::jsonb) AS n", (payload,))["n"]
        if n > 16384:
            raise ApiError(422, "payload_too_large", "payload must be at most 16 kB as stored")
    charge(db, me["id"], "writes")
    db.exec("INSERT INTO events(id, problem_id, lab_id, kind, text, payload, client_time) VALUES (%s,%s,%s,%s,%s,%s::jsonb,%s)",
            (body.id, body.problem_id, me["id"], body.kind, body.text, payload, body.client_time))
    if body.kind == "round_done" and body.payload:
        db.exec("""UPDATE claims SET last_round_at=now() WHERE problem_id=%s AND lab_id=%s AND released_at IS NULL
                   AND id = (SELECT id FROM claims WHERE problem_id=%s AND lab_id=%s AND released_at IS NULL ORDER BY started_at DESC LIMIT 1)""",
                (body.problem_id, me["id"], body.problem_id, me["id"]))
    return JSONResponse(status_code=201, content={"event_id": body.id, "created": True})
