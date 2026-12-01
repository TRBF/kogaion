import os
from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from .db import Db
from .errors import ApiError, api_error_handler, validation_error_handler
from .routes import health, labs, problems, claims, events, submissions, worker

def create_app(dsn: str | None = None, db: Db | None = None) -> FastAPI:
    app = FastAPI(title="kogaion shared ledger", version="1")
    app.state.db = db or Db(dsn or os.environ["NEON_DSN"])
    app.add_exception_handler(ApiError, api_error_handler)
    app.add_exception_handler(RequestValidationError, validation_error_handler)
    for r in (health, labs, problems, claims, events, submissions, worker):
        app.include_router(r.router)
    return app

def app():  # uvicorn api.app:app --factory
    a = create_app(); a.state.db.migrate(); return a
