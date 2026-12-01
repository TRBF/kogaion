import os
import psycopg
from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from .db import Db
from .errors import ApiError, api_error_handler, validation_error_handler, data_error_handler
from .routes import health, labs, problems, claims, events, submissions, worker

MAX_JSON_BODY = 256 * 1024  # every route but the gzip upload, which enforces its own 3 MiB cap

class BodyCap:
    """Pure ASGI middleware: refuse request bodies over MAX_JSON_BODY before any handler (or budget charge)
    runs. A body without Content-Length (chunked) is refused too, since its size is unknown up front."""
    def __init__(self, app, limit=MAX_JSON_BODY, exempt=(("POST", "/submissions"),)):
        self.app, self.limit, self.exempt = app, limit, set(exempt)

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http" or (scope["method"], scope["path"]) in self.exempt:
            return await self.app(scope, receive, send)
        headers = dict(scope.get("headers") or [])
        cl, te = headers.get(b"content-length"), headers.get(b"transfer-encoding")
        too_big = False
        if cl is not None:
            try: too_big = int(cl) > self.limit
            except ValueError: too_big = True
        elif te is not None:
            too_big = True
        if too_big:
            resp = JSONResponse(status_code=413, content={"error": "payload_too_large",
                                                          "detail": f"request body must be at most {self.limit} bytes with a Content-Length",
                                                          "retry": False})
            return await resp(scope, receive, send)
        return await self.app(scope, receive, send)

def create_app(dsn: str | None = None, db: Db | None = None) -> FastAPI:
    app = FastAPI(title="kogaion shared ledger", version="1")
    app.state.db = db or Db(dsn or os.environ["NEON_DSN"])
    app.add_exception_handler(ApiError, api_error_handler)
    app.add_exception_handler(RequestValidationError, validation_error_handler)
    app.add_exception_handler(psycopg.DataError, data_error_handler)
    app.add_middleware(BodyCap)
    for r in (health, labs, problems, claims, events, submissions, worker):
        app.include_router(r.router)
    return app

def app():  # uvicorn api.app:app --factory
    a = create_app(); a.state.db.migrate(); return a
