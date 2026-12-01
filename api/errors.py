import logging
import psycopg
from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

logger = logging.getLogger(__name__)

class ApiError(Exception):
    def __init__(self, status: int, code: str, detail: str = "", retry: bool = False, **extra):
        self.status, self.code, self.detail, self.retry, self.extra = status, code, detail, retry, extra

async def api_error_handler(_: Request, e: ApiError):
    body = {"error": e.code, "detail": e.detail, "retry": e.retry, **e.extra}
    return JSONResponse(status_code=e.status, content=body)

async def validation_error_handler(_: Request, e: RequestValidationError):
    detail = "; ".join(
        f"{'.'.join(str(p) for p in err['loc'])}: {err['msg']}" for err in e.errors()
    )
    return JSONResponse(status_code=422, content={"error": "validation_error", "detail": detail, "retry": False})

async def data_error_handler(_: Request, e: psycopg.DataError):
    """Postgres rejected a malformed uuid or timestamp the client sent: a 400, not a 500. Only the two
    narrow DataError subtypes this is registered for reach here; any other DataError keeps propagating
    as a 500, since that signals a real bug rather than a client mistake."""
    logger.warning("rejecting malformed id or timestamp: %s", e, exc_info=e)
    return JSONResponse(status_code=400, content={"error": "invalid_id", "detail": "malformed id or timestamp", "retry": False})
