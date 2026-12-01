import hashlib, shutil, subprocess, sys
from pathlib import Path
import pytest
ROOT = Path(__file__).resolve().parents[2]
MINT = str(ROOT / "scripts" / "mint_key.py")
pytestmark = pytest.mark.skipif(not shutil.which("psql"), reason="psql not installed")

def _run(*args):
    return subprocess.run([sys.executable, MINT, *args], capture_output=True, text=True, check=True).stdout

def _key(out):
    return out.split("key (shown once): ")[1].strip()

def test_mint_worker_key_is_usable_and_rotates(db, pg_dsn, client):
    key = _key(_run("--dsn", pg_dsn, "--role", "worker", "--name", "vm-1"))
    row = db.one("SELECT id, role, name FROM labs WHERE key_hash=%s", (hashlib.sha256(key.encode()).hexdigest(),))
    assert row and row["role"] == "worker" and row["name"] == "vm-1"
    assert client.post("/worker/heartbeat", json={"lean": "x", "mathlib_rev": "y"}, headers={"Authorization": f"Bearer {key}"}).status_code == 200
    key2 = _key(_run("--dsn", pg_dsn, "--rotate", str(row["id"])))
    assert key2 != key
    assert client.post("/worker/heartbeat", json={"lean": "x", "mathlib_rev": "y"}, headers={"Authorization": f"Bearer {key}"}).status_code == 401
    assert client.post("/worker/heartbeat", json={"lean": "x", "mathlib_rev": "y"}, headers={"Authorization": f"Bearer {key2}"}).status_code == 200

def test_mint_maintainer_can_review(db, pg_dsn, client):
    key = _key(_run("--dsn", pg_dsn, "--role", "maintainer", "--name", "kogaion"))
    r = client.post("/submissions/00000000-0000-0000-0000-000000000000/review", json={"gate": "fidelity", "verdict": "pass", "report": "x"},
                    headers={"Authorization": f"Bearer {key}"})
    assert r.status_code == 404  # authorised as maintainer; the submission just does not exist

def test_mint_rejects_bad_args(pg_dsn):
    r = subprocess.run([sys.executable, MINT, "--dsn", pg_dsn, "--role", "lab", "--name", "x"], capture_output=True, text=True)
    assert r.returncode != 0
    r = subprocess.run([sys.executable, MINT, "--dsn", pg_dsn, "--rotate", "not-a-uuid"], capture_output=True, text=True)
    assert r.returncode != 0 and "uuid" in (r.stderr + r.stdout).lower()
