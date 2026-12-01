import base64, hashlib, secrets
from fastapi import Depends, Request
from .errors import ApiError

WRITES_PER_DAY, SUBMISSIONS_PER_DAY, LIVE_CLAIMS, REG_PER_IP = 200, 5, 5, 3

def new_key():
    key = base64.urlsafe_b64encode(secrets.token_bytes(32)).decode().rstrip("=")
    return key, hashlib.sha256(key.encode()).hexdigest()

def hash_key(key: str) -> str:
    return hashlib.sha256(key.encode()).hexdigest()

def _seconds_to_midnight(db) -> int:
    return int(db.one("SELECT EXTRACT(EPOCH FROM (date_trunc('day', now() AT TIME ZONE 'UTC') + interval '1 day' - (now() AT TIME ZONE 'UTC'))) AS s")["s"])

def require_role(*roles):
    def dep(request: Request):
        db = request.app.state.db
        auth = request.headers.get("authorization", "")
        if not auth.startswith("Bearer "):
            raise ApiError(401, "unauthorized", "missing bearer key")
        row = db.one("SELECT id, name, role, disabled_at FROM labs WHERE key_hash=%s", (hash_key(auth[7:]),))
        if not row:
            raise ApiError(401, "unauthorized", "unknown key")
        if row["role"] not in roles:
            raise ApiError(403, "forbidden", f"role {row['role']} not allowed")
        if row["disabled_at"] is not None:
            raise ApiError(401, "unauthorized", "disabled key")
        row["id"] = str(row["id"])
        del row["disabled_at"]
        return row
    return Depends(dep)

def charge(db, lab_id: str, kind: str):
    assert kind in ("writes", "submissions"), kind  # interpolated into SQL below: never a caller-supplied string
    limit = WRITES_PER_DAY if kind == "writes" else SUBMISSIONS_PER_DAY
    row = db.one(f"""INSERT INTO budgets(lab_id, day, {kind}) VALUES (%s, (now() AT TIME ZONE 'UTC')::date, 1)
                     ON CONFLICT (lab_id, day) DO UPDATE SET {kind} = budgets.{kind} + 1 RETURNING {kind} AS n""", (lab_id,))
    if row["n"] > limit:
        raise ApiError(429, "budget_exceeded", f"{kind} limit {limit}/day", retry=True, retry_after=_seconds_to_midnight(db))

def charge_registration(db, ip: str):
    row = db.one("""INSERT INTO reg_budget(ip, day, n) VALUES (%s, (now() AT TIME ZONE 'UTC')::date, 1)
                    ON CONFLICT (ip, day) DO UPDATE SET n = reg_budget.n + 1 RETURNING n""", (ip,))
    if row["n"] > REG_PER_IP:
        raise ApiError(429, "registration_limit", f"{REG_PER_IP} registrations per day", retry=True, retry_after=_seconds_to_midnight(db))

def display_name(db, lab_id: str, name: str) -> str:
    ok = db.one("SELECT 1 AS x FROM submissions WHERE lab_id=%s AND accepted_at IS NOT NULL LIMIT 1", (lab_id,))
    return name if ok else f"lab-{lab_id.replace('-','')[:6]}"
