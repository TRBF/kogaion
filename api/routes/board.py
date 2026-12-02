import time
from datetime import datetime, timezone
from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse
from .. import board
from .problems import live_claims_by_problem, problem_summary
from .submissions import PUBLIC_WHERE, _FULL_FIELDS, _public_row

router = APIRouter()
BOARD_TTL_S = 60   # one database pass per minute at most, however many readers the website has

@router.get("/board")
def public_board(request: Request):
    """The whole board for the website: no key, read-only, the shape of site/data/shared.json.
    Cached in the process for BOARD_TTL_S (app.state.board_ttl overrides, tests set 0); CORS open for GET."""
    app = request.app
    ttl = getattr(app.state, "board_ttl", BOARD_TTL_S)
    cached = getattr(app.state, "board_cache", None)
    now = time.monotonic()
    if cached is None or now - cached["at"] >= ttl:
        db = app.state.db
        rows = db.all("SELECT p.id FROM problems p JOIN problem_status ps ON ps.problem_id=p.id ORDER BY p.created_at DESC LIMIT 2000")
        claims = live_claims_by_problem(db)
        problems = [problem_summary(db, r["id"], claims) for r in rows]
        subs = db.all(f"SELECT {_FULL_FIELDS} FROM submissions s JOIN labs l ON l.id=s.lab_id WHERE {PUBLIC_WHERE} ORDER BY s.created_at DESC LIMIT 500")
        body = board.build(problems, [_public_row(db, r) for r in subs], datetime.now(timezone.utc).isoformat(timespec="seconds"))
        cached = app.state.board_cache = {"at": now, "body": body}
    return JSONResponse(cached["body"], headers={"Cache-Control": f"public, max-age={BOARD_TTL_S}", "Access-Control-Allow-Origin": "*"})
