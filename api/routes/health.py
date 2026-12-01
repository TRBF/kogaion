from fastapi import APIRouter, Request
router = APIRouter()

@router.get("/health")
def health(request: Request):
    db = request.app.state.db
    q = db.one("""SELECT count(*) FILTER (WHERE worker_state='queued') AS depth,
                         COALESCE(EXTRACT(EPOCH FROM (now() - min(created_at) FILTER (WHERE worker_state='queued'))),0) AS oldest
                  FROM submissions""")
    hb = db.one("SELECT EXTRACT(EPOCH FROM (now()-seen_at)) AS age FROM worker_heartbeat WHERE id=1")
    return {"db": "ok", "queue_depth": int(q["depth"]), "oldest_queued_age_s": int(q["oldest"]),
            "worker_last_seen_s": int(hb["age"]) if hb else None}

@router.get("/toolchain")
def toolchain(request: Request):
    hb = request.app.state.db.one("SELECT lean, mathlib_rev FROM worker_heartbeat WHERE id=1")
    return hb or {"lean": None, "mathlib_rev": None}
