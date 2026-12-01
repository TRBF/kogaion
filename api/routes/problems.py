import re
from typing import Optional
from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from ..auth import require_role, charge, display_name
from ..errors import ApiError
router = APIRouter()
SOURCE_KEY = re.compile(r"^(erdos|kourovka|arxiv|mo|oeis|wiki|other):[A-Za-z0-9._#/-]{1,120}$")
SIMILARITY = 0.45

class NewProblem(BaseModel):
    statement_verbatim: str = Field(min_length=10, max_length=20000)
    source_citation: str = Field(min_length=3, max_length=2000)
    source_url: Optional[str] = None
    source_key: Optional[str] = None
    title: str = Field(min_length=3, max_length=200)
    local_slug: str = Field(min_length=1, max_length=120)
    confirm_new: bool = False
    pick: Optional[str] = None

class Assessment(BaseModel):
    problem_id: str
    N: float = Field(ge=1, le=5)
    T: float = Field(ge=0, le=1)
    lit_verdict: Optional[str] = Field(default=None, max_length=40)
    local_status: Optional[str] = Field(default=None, max_length=40)
    lit_check_sha: Optional[str] = None

def _alias(db, lab_id, slug, pid):
    db.exec("""INSERT INTO aliases(lab_id, local_slug, problem_id) VALUES (%s,%s,%s)
               ON CONFLICT (lab_id, local_slug) DO UPDATE SET problem_id=EXCLUDED.problem_id""", (lab_id, slug, pid))

def _assessment(db, pid):
    m = db.one("""SELECT a.n, a.t, a.lit_verdict FROM assessments a JOIN labs l ON l.id=a.lab_id
                  WHERE a.problem_id=%s AND l.role='maintainer'""", (pid,))
    agg = db.one("""SELECT percentile_cont(0.5) WITHIN GROUP (ORDER BY n) AS n,
                           percentile_cont(0.5) WITHIN GROUP (ORDER BY t) AS t, count(*) AS labs
                    FROM assessments a JOIN labs l ON l.id=a.lab_id WHERE a.problem_id=%s AND l.role='lab'""", (pid,))
    if m:
        return {"N": round(float(m["n"]), 3) if m["n"] is not None else None,
                "T": round(float(m["t"]), 3) if m["t"] is not None else None,
                "labs": int(agg["labs"]), "lit_verdict": m["lit_verdict"], "maintainer": True}
    return {"N": round(float(agg["n"]), 3) if agg["n"] is not None else None,
            "T": round(float(agg["t"]), 3) if agg["t"] is not None else None,
            "labs": int(agg["labs"]), "lit_verdict": None, "maintainer": False}

def _claim(c):
    return {"lab": f"lab-{str(c['lab_id']).replace('-','')[:6]}", "since": c["started_at"].isoformat()}

def live_claims_by_problem(db, pids=None):
    """Live claims grouped by problem id, in one query (pids=None: every problem)."""
    rows = db.all("""SELECT problem_id, lab_id, started_at FROM live_claims
                     WHERE (%s::uuid[] IS NULL OR problem_id = ANY(%s::uuid[])) ORDER BY started_at""", (pids, pids))
    out = {}
    for c in rows:
        out.setdefault(str(c["problem_id"]), []).append(_claim(c))
    return out

def problem_summary(db, pid, claims=None):
    """claims: a live_claims_by_problem() result, so list callers fetch every claim in one query."""
    p = db.one("""SELECT p.id, p.canonical_slug, p.source_key, p.title, p.source_citation, p.source_url, p.created_at, ps.status
                  FROM problems p JOIN problem_status ps ON ps.problem_id=p.id WHERE p.id=%s""", (pid,))
    if not p:
        return None
    p["id"] = str(p["id"]); p["created_at"] = p["created_at"].isoformat()
    p["claims"] = (claims if claims is not None else live_claims_by_problem(db, [p["id"]])).get(p["id"], [])
    p["live_claims"] = len(p["claims"])
    p["assessment"] = _assessment(db, pid)
    acc = db.one("""SELECT s.id, s.summary, s.claimed_status, s.novelty_verdict, s.fidelity_verdict, s.axioms, s.lab_id, l.name
                    FROM submissions s JOIN labs l ON l.id=s.lab_id
                    WHERE s.problem_id=%s AND s.accepted_at IS NOT NULL ORDER BY s.accepted_at DESC LIMIT 1""", (pid,))
    p["accepted"] = None if not acc else {"submission_id": str(acc["id"]), "summary": acc["summary"], "novelty": acc["novelty_verdict"],
                                          "fidelity": acc["fidelity_verdict"], "axioms": acc["axioms"],
                                          "lab": display_name(db, str(acc["lab_id"]), acc["name"])}
    return p

@router.post("/problems")
def create_problem(body: NewProblem, request: Request, me=require_role("lab", "maintainer")):
    db = request.app.state.db
    if body.source_key and not SOURCE_KEY.match(body.source_key):
        raise ApiError(400, "invalid_source_key", "format <erdos|kourovka|arxiv|mo|oeis|wiki|other>:<id>")
    if body.pick:
        if not db.one("SELECT 1 AS x FROM problems WHERE id=%s", (body.pick,)):
            raise ApiError(404, "not_found", "pick: unknown problem")
        charge(db, me["id"], "writes")
        _alias(db, me["id"], body.local_slug, body.pick)
        return {"problem_id": body.pick, "created": False}
    if body.source_key:
        ex = db.one("SELECT id FROM problems WHERE source_key=%s", (body.source_key,))
        if ex:
            charge(db, me["id"], "writes")
            _alias(db, me["id"], body.local_slug, ex["id"])
            return {"problem_id": str(ex["id"]), "created": False}
    if not body.confirm_new:
        dups = db.all("""SELECT id, title, GREATEST(similarity(title,%s), similarity(left(statement_verbatim,300), left(%s,300))) AS sim
                         FROM problems WHERE similarity(title,%s) >= %s OR similarity(left(statement_verbatim,300), left(%s,300)) >= %s
                         ORDER BY sim DESC LIMIT 5""",
                      (body.title, body.statement_verbatim, body.title, SIMILARITY, body.statement_verbatim, SIMILARITY))
        if dups:
            raise ApiError(409, "possible_duplicates", "pass pick=<id> or confirm_new=true",
                           possible_duplicates=[{"id": str(d["id"]), "title": d["title"], "similarity": round(float(d["sim"]), 3)} for d in dups])
    charge(db, me["id"], "writes")
    row = db.one("""INSERT INTO problems(canonical_slug, source_key, title, statement_verbatim, source_citation, source_url, created_by)
                    VALUES (%s,%s,%s,%s,%s,%s,%s) RETURNING id""",
                 (body.local_slug, body.source_key, body.title, body.statement_verbatim, body.source_citation, body.source_url, me["id"]))
    _alias(db, me["id"], body.local_slug, row["id"])
    return JSONResponse(status_code=201, content={"problem_id": str(row["id"]), "created": True})

@router.get("/problems")
def list_problems(request: Request, status: Optional[str] = None, since: Optional[str] = None, me=require_role("lab", "maintainer", "worker")):
    db = request.app.state.db
    rows = db.all("""SELECT p.id FROM problems p JOIN problem_status ps ON ps.problem_id=p.id
                     WHERE (%s::text IS NULL OR ps.status=%s) AND (%s::timestamptz IS NULL OR p.created_at >= %s)
                     ORDER BY p.created_at DESC LIMIT 2000""", (status, status, since, since))
    claims = live_claims_by_problem(db)
    out = [problem_summary(db, r["id"], claims) for r in rows]
    aliases = {a["local_slug"]: str(a["problem_id"]) for a in db.all("SELECT local_slug, problem_id FROM aliases WHERE lab_id=%s", (me["id"],))}
    return {"problems": out, "aliases": aliases}

@router.get("/problems/{pid}")
def get_problem(pid: str, request: Request, me=require_role("lab", "maintainer", "worker")):
    db = request.app.state.db
    p = problem_summary(db, pid)
    if not p:
        raise ApiError(404, "not_found", "problem")
    p["statement_verbatim"] = db.one("SELECT statement_verbatim FROM problems WHERE id=%s", (pid,))["statement_verbatim"]
    p["events"] = [{"id": str(e["id"]), "kind": e["kind"], "text": e["text"], "payload": e["payload"], "lab": f"lab-{str(e['lab_id']).replace('-','')[:6]}",
                    "received_at": e["received_at"].isoformat()}
                   for e in db.all("SELECT id, kind, text, payload, lab_id, received_at FROM events WHERE problem_id=%s ORDER BY received_at DESC LIMIT 50", (pid,))]
    a = db.one("SELECT local_slug FROM aliases WHERE lab_id=%s AND problem_id=%s", (me["id"], pid))
    p["your_slug"] = a["local_slug"] if a else None
    return p

@router.post("/assessments")
def upsert_assessment(body: Assessment, request: Request, me=require_role("lab", "maintainer")):
    db = request.app.state.db
    if not db.one("SELECT 1 AS x FROM problems WHERE id=%s", (body.problem_id,)):
        raise ApiError(404, "not_found", "problem")
    charge(db, me["id"], "writes")
    db.exec("""INSERT INTO assessments(problem_id, lab_id, n, t, lit_verdict, local_status, lit_check_sha, at)
               VALUES (%s,%s,%s,%s,%s,%s,%s,now())
               ON CONFLICT (problem_id, lab_id) DO UPDATE SET n=EXCLUDED.n, t=EXCLUDED.t, lit_verdict=EXCLUDED.lit_verdict,
               local_status=EXCLUDED.local_status, lit_check_sha=EXCLUDED.lit_check_sha, at=now()""",
            (body.problem_id, me["id"], body.N, body.T, body.lit_verdict, body.local_status, body.lit_check_sha))
    return {"ok": True}
