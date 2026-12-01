from fastapi import Request
from fastapi.responses import JSONResponse

class ApiError(Exception):
    def __init__(self, status: int, code: str, detail: str = "", retry: bool = False, **extra):
        self.status, self.code, self.detail, self.retry, self.extra = status, code, detail, retry, extra

async def api_error_handler(_: Request, e: ApiError):
    body = {"error": e.code, "detail": e.detail, "retry": e.retry, **e.extra}
    return JSONResponse(status_code=e.status, content=body)
