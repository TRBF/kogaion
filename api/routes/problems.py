from fastapi import APIRouter, Request
from ..auth import require_role
router = APIRouter()

@router.get("/problems")
def list_problems(request: Request, me=require_role("lab", "maintainer", "worker")):
    return {"problems": []}
