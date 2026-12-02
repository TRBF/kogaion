import base64, hashlib, json
from typing import Literal, Optional
from fastapi import APIRouter, BackgroundTasks, Request
from fastapi.responses import JSONResponse
from starlette.concurrency import run_in_threadpool
from pydantic import BaseModel, Field
from ..auth import require_role, charge, display_name
from ..errors import ApiError
from .. import archive
router = APIRouter()
MAX_BYTES = 3 * 1024 * 1024
# the lab ledger's status vocabulary, in scripts/ledger.py ORDER (a test keeps the two in step)
CLAIMED_STATUSES = ("SOLVED_FORMAL", "SOLVED_INFORMAL", "PARTIAL", "UNVERIFIED", "IN_PROGRESS", "OPEN", "CANDIDATE",
                    "STALLED", "REJECTED", "KNOWN_RESULT", "ALREADY_SOLVED", "AMBIGUOUS", "SKIPPED")

class Review(BaseModel):
    gate: Literal["fidelity", "novelty"]
    verdict: str
    report: str = Field(max_length=65536)
    citation: Optional[str] = Field(default=None, max_length=2000)

def try_accept(db, sid) -> bool:
    n = db.exec("""UPDATE submissions SET accepted_at=now() WHERE id=%s AND accepted_at IS NULL AND kind='lean'
                   AND build_verdict='pass' AND fidelity_verdict IN ('pass','partial') AND novelty_verdict IS NOT NULL""", (sid,))
    return n == 1

def mark_archive_pending(db, sid) -> bool:
    """Eligible for an archive PR: accepted lean submission, or informal with both maintainer gates recorded and fidelity not 'fail'."""
    n = db.exec("""UPDATE submissions SET archive_state='pending', archive_at=now() WHERE id=%s AND archive_state IS NULL AND
                   (accepted_at IS NOT NULL OR (kind='informal' AND fidelity_verdict IN ('pass','partial') AND novelty_verdict IS NOT NULL))""", (sid,))
    return n == 1

def archive_after_gate(db, sid, request, background) -> bool:
    """After any gate that may complete acceptance (a review, or the worker's verdict): mark the row pending and
    queue the archive run; also queue it when earlier rows are still waiting for a retry."""
    if mark_archive_pending(db, sid) or db.one(f"""SELECT 1 AS x FROM submissions WHERE {archive.ARCHIVE_DUE_SQL}
                                                 AND archive_attempts < %s LIMIT 1""", (archive.MAX_ATTEMPTS,)):
        return archive.schedule(background, request.app)
    return False

def _public_row(db, r):
    row = {"id": str(r["id"]), "problem_id": str(r["problem_id"]),
           "lab": display_name(db, str(r["lab_id"]), r["lab_name"]),
           "kind": r["kind"], "claimed_status": r["claimed_status"],
           "summary": r["summary"] if r["accepted_at"] else None,  # free text is public only after review
           "worker_state": r["worker_state"], "build_verdict": r["build_verdict"],
           "fidelity_verdict": r["fidelity_verdict"], "novelty_verdict": r["novelty_verdict"],
           "accepted_at": r["accepted_at"].isoformat() if r["accepted_at"] else None,
           "archive_pr": r["archive_pr"], "created_at": r["created_at"].isoformat()}
    if r["build_verdict"] == "pass":
        # worker-produced from kernel-checked code (unlike the lab's free-text `summary`), so these are
        # safe to expose to any lab role as soon as the build passes, before acceptance.
        manifest = r["manifest"] or {}
        row["checked_statement"] = r["checked_statement"]
        row["manifest"] = {"theorems": manifest.get("theorems"), "bounded_computation": manifest.get("bounded_computation")}
        row["axioms"] = r["axioms"]
    return row

# which submissions any lab (and GET /board) may list: accepted ones, and live ones that have not failed a gate
PUBLIC_WHERE = """s.accepted_at IS NOT NULL OR (s.worker_state <> 'dead' AND COALESCE(s.build_verdict,'') NOT LIKE 'fail%' AND COALESCE(s.fidelity_verdict,'')<>'fail')"""

_FULL_FIELDS = """s.id, s.problem_id, s.lab_id, l.name AS lab_name, s.kind, s.claimed_status, s.summary, s.manifest,
                   s.payload_sha256, s.payload_bytes, s.payload_deleted_at,
                   s.lease_until, s.lease_count, s.worker_state, s.build_verdict, s.toolchain, s.checked_statement, s.axioms,
                   left(s.build_log, 65536) AS build_log, s.fidelity_verdict, s.fidelity_report, s.fidelity_at, s.novelty_verdict,
                   s.novelty_citation, s.novelty_report, s.novelty_at, s.accepted_at, s.archive_pr,
                   s.archive_state, s.archive_attempts, s.archive_error, s.archive_at, s.created_at"""

def _full_row(r):
    """The full submission projection (everything but the raw payload bytes): a lab's own submissions,
    and -- for GET /submissions -- what maintainers and the worker see for every submission."""
    r = dict(r)
    for k in ("id", "problem_id", "lab_id"): r[k] = str(r[k])
    for k in ("lease_until", "fidelity_at", "novelty_at", "accepted_at", "created_at", "payload_deleted_at", "archive_at"):
        r[k] = r[k].isoformat() if r[k] else None
    del r["lab_name"]
    return r

def _row(db, sid, me=None):
    # the detail view also carries the log's last 64 KiB: a failing build usually reports at the end
    r = db.one(f"""SELECT {_FULL_FIELDS}, right(s.build_log, 65536) AS build_log_tail
                  FROM submissions s JOIN labs l ON l.id=s.lab_id WHERE s.id=%s""", (sid,))
    if not r:
        raise ApiError(404, "not_found", "submission")
    if me is not None and me["role"] == "lab" and me["id"] != str(r["lab_id"]):
        return _public_row(db, r)
    return _full_row(r)

@router.post("/submissions")
async def upload(request: Request, problem_id: str, kind: Literal["lean", "informal"], claimed_status: Literal[CLAIMED_STATUSES], summary: str = "",
                 me=require_role("lab", "maintainer")):
    # only the body read is async; every check and all database work runs in the threadpool (sync psycopg pool)
    _precheck(request, kind, summary)  # includes the Content-Length cap, so nothing oversize is ever buffered
    body = await request.body()
    sid = await run_in_threadpool(_store_submission, request.app.state.db, me, problem_id, kind, claimed_status, summary,
                                  request.headers, body)
    return JSONResponse(status_code=201, content={"submission_id": sid})

def _precheck(request, kind, summary):
    """Header-only checks, in the order clients have always seen them; no I/O."""
    if request.headers.get("content-type", "").split(";")[0].strip() != "application/gzip":
        raise ApiError(415, "unsupported_media_type", "Content-Type must be application/gzip")
    try:
        manifest = json.loads(base64.b64decode(request.headers.get("x-manifest", "")))
        assert isinstance(manifest, dict) and isinstance(manifest.get("theorems"), list)
    except Exception:
        raise ApiError(422, "bad_manifest", "X-Manifest must be base64 JSON with a theorems list")
    if kind == "lean" and not manifest["theorems"]:
        raise ApiError(422, "bad_manifest", "theorems must be non-empty for kind=lean")
    if len(summary) > 2000:
        raise ApiError(422, "summary_too_long", "summary <= 2000 chars")
    content_length = request.headers.get("content-length")
    if content_length is None:
        raise ApiError(411, "length_required", "Content-Length header is required")
    try:
        declared_bytes = int(content_length)
    except ValueError:
        raise ApiError(411, "length_required", "Content-Length header is required")
    if declared_bytes > MAX_BYTES:
        raise ApiError(413, "payload_too_large", "gzip payload must be <= 3 MiB")

def _store_submission(db, me, problem_id, kind, claimed_status, summary, headers, body) -> str:
    if len(body) > MAX_BYTES:
        raise ApiError(413, "payload_too_large", "gzip payload must be <= 3 MiB")
    manifest = json.loads(base64.b64decode(headers.get("x-manifest", "")))
    if not db.one("SELECT 1 AS x FROM problems WHERE id=%s", (problem_id,)):
        raise ApiError(404, "not_found", "problem")
    charge(db, me["id"], "submissions")
    row = db.one("""INSERT INTO submissions(problem_id, lab_id, kind, claimed_status, summary, manifest, payload, payload_sha256, payload_bytes)
                    VALUES (%s,%s,%s,%s,%s,%s::jsonb,%s,%s,%s) RETURNING id""",
                 (problem_id, me["id"], kind, claimed_status, summary, json.dumps(manifest), body, hashlib.sha256(body).hexdigest(), len(body)))
    return str(row["id"])

@router.get("/submissions/{sid}")
def get_submission(sid: str, request: Request, me=require_role("lab", "maintainer", "worker")):
    return _row(request.app.state.db, sid, me)

@router.get("/submissions")
def list_public(request: Request, me=require_role("lab", "maintainer", "worker")):
    db = request.app.state.db
    rows = db.all(f"""SELECT {_FULL_FIELDS}
                     FROM submissions s JOIN labs l ON l.id=s.lab_id
                     WHERE {PUBLIC_WHERE}
                     ORDER BY s.created_at DESC LIMIT 500""")
    if me["role"] in ("maintainer", "worker"):
        return {"submissions": [_full_row(r) for r in rows]}
    return {"submissions": [_public_row(db, r) for r in rows]}

@router.post("/submissions/{sid}/review")
def review(sid: str, body: Review, request: Request, background: BackgroundTasks, me=require_role("maintainer")):
    db = request.app.state.db
    _row(db, sid)
    if body.gate == "fidelity":
        if body.verdict not in ("pass", "partial", "fail"):
            raise ApiError(422, "bad_verdict", "fidelity verdict: pass|partial|fail")
        db.exec("UPDATE submissions SET fidelity_verdict=%s, fidelity_report=%s, fidelity_at=now() WHERE id=%s", (body.verdict, body.report, sid))
    else:
        if body.verdict not in ("new", "independent_reproof", "known"):
            raise ApiError(422, "bad_verdict", "novelty verdict: new|independent_reproof|known")
        db.exec("UPDATE submissions SET novelty_verdict=%s, novelty_citation=%s, novelty_report=%s, novelty_at=now() WHERE id=%s",
                (body.verdict, body.citation, body.report, sid))
    accepted = try_accept(db, sid)
    archive_after_gate(db, sid, request, background)
    return {"ok": True, "accepted": accepted}
