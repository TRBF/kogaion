import os
import warnings
import psycopg
from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from .db import Db
from .errors import ApiError, api_error_handler, validation_error_handler, data_error_handler
from .routes import health, labs, problems, claims, events, submissions, worker, board
from . import github_app

MAX_JSON_BODY = 256 * 1024  # every route but the gzip upload, which enforces its own 3 MiB cap
VERDICT_BODY_LIMIT = 1_310_720  # 1.25 MiB: /worker/verdict carries a Lean build log up to 1,000,000 chars

class BodyCap:
    """Pure ASGI middleware: refuse request bodies over the per-route limit before any handler (or budget
    charge) runs. A body without Content-Length (chunked) is refused too, since its size is unknown up front.
    `/submissions` is exempt here because its own Content-Length check (and its larger gzip cap) applies instead."""
    def __init__(self, app, limit=MAX_JSON_BODY, exempt=(("POST", "/submissions"),),
                 limits=(( ("POST", "/worker/verdict"), VERDICT_BODY_LIMIT),)):
        self.app, self.limit, self.exempt = app, limit, set(exempt)
        self.limits = dict(limits)

    async def __call__(self, scope, receive, send):
        key = (scope.get("method"), scope.get("path"))
        if scope["type"] != "http" or key in self.exempt:
            return await self.app(scope, receive, send)
        limit = self.limits.get(key, self.limit)
        headers = dict(scope.get("headers") or [])
        cl, te = headers.get(b"content-length"), headers.get(b"transfer-encoding")
        too_big = False
        if cl is not None:
            try: too_big = int(cl) > limit
            except ValueError: too_big = True
        elif te is not None:
            too_big = True
        if too_big:
            resp = JSONResponse(status_code=413, content={"error": "payload_too_large",
                                                          "detail": f"request body must be at most {limit} bytes with a Content-Length",
                                                          "retry": False})
            return await resp(scope, receive, send)
        return await self.app(scope, receive, send)

def database_url() -> str:
    """The Postgres connection string from DATABASE_URL (any PostgreSQL 16; add sslmode=require for a remote server)."""
    dsn = os.environ.get("DATABASE_URL")
    if dsn:
        return dsn
    # Deprecated 2026-12-01: NEON_DSN is the pre-amendment name. Accepted for one release, then removed.
    dsn = os.environ.get("NEON_DSN")
    if dsn:
        warnings.warn("NEON_DSN is deprecated; set DATABASE_URL instead", DeprecationWarning, stacklevel=2)
        return dsn
    raise RuntimeError("DATABASE_URL is not set (a postgresql:// connection string)")

def create_app(dsn: str | None = None, db: Db | None = None, github=None) -> FastAPI:
    app = FastAPI(title="kogaion shared ledger", version="1")
    app.state.db = db or Db(dsn or database_url())
    app.state.github = github if github is not None else github_app.from_env()   # None: archive disabled
    app.add_exception_handler(ApiError, api_error_handler)
    app.add_exception_handler(RequestValidationError, validation_error_handler)
    app.add_exception_handler(psycopg.errors.InvalidTextRepresentation, data_error_handler)
    app.add_exception_handler(psycopg.errors.InvalidDatetimeFormat, data_error_handler)
    app.add_middleware(BodyCap)
    for r in (health, labs, problems, claims, events, submissions, worker, board):
        app.include_router(r.router)
    return app

def app():  # uvicorn api.app:app --factory
    a = create_app(); a.state.db.migrate(); return a
