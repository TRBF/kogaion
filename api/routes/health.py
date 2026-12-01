from fastapi import APIRouter, Request
router = APIRouter()

@router.get("/health")
def health(request: Request):
    db = request.app.state.db
    # only Lean submissions are ever leased by the worker; informal ones stay 'queued' for maintainer review
    q = db.one("""SELECT count(*) AS depth, COALESCE(EXTRACT(EPOCH FROM (now() - min(created_at))),0) AS oldest
                  FROM submissions WHERE worker_state='queued' AND kind='lean'""")
    hb = db.one("SELECT EXTRACT(EPOCH FROM (now()-seen_at)) AS age FROM worker_heartbeat WHERE id=1")
    ap = db.one("SELECT count(*) AS n FROM submissions WHERE archive_state IN ('pending','opening','failed') AND archive_attempts < 5")
    return {"db": "ok", "queue_depth": int(q["depth"]), "oldest_queued_age_s": int(q["oldest"]),
            "worker_last_seen_s": int(hb["age"]) if hb else None, "archive_pending": int(ap["n"])}

@router.get("/toolchain")
def toolchain(request: Request):
    hb = request.app.state.db.one("SELECT lean, mathlib_rev FROM worker_heartbeat WHERE id=1")
    return hb or {"lean": None, "mathlib_rev": None}
