from fastapi import APIRouter, Request
from pydantic import BaseModel, Field
from ..auth import new_key, require_role, charge_registration
from ..errors import ApiError
router = APIRouter()

class Register(BaseModel):
    name: str = Field(min_length=1, max_length=40)
    accept_licence: bool = False

@router.post("/labs", status_code=201)
def register(body: Register, request: Request):
    db = request.app.state.db
    if not body.accept_licence:
        raise ApiError(400, "licence_required", "set accept_licence=true to register")
    ip = request.client.host if request.client else "0.0.0.0"
    charge_registration(db, ip)
    key, h = new_key()
    row = db.one("INSERT INTO labs(name,key_hash,role,licence_accepted_at,reg_ip) VALUES (%s,%s,'lab',now(),%s) RETURNING id", (body.name, h, ip))
    return {"lab_id": str(row["id"]), "key": key}

@router.post("/labs/rotate")
def rotate(request: Request, me=require_role("lab", "maintainer", "worker")):
    key, h = new_key()
    request.app.state.db.exec("UPDATE labs SET key_hash=%s WHERE id=%s", (h, me["id"]))
    return {"lab_id": me["id"], "key": key}

@router.post("/labs/{lab_id}/disable")
def disable(lab_id: str, request: Request, me=require_role("maintainer")):
    n = request.app.state.db.exec("UPDATE labs SET disabled_at=now() WHERE id=%s AND disabled_at IS NULL", (lab_id,))
    if n == 0:
        raise ApiError(404, "not_found", "lab not found or already disabled")
    return {"disabled": lab_id}
