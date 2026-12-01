import os, shutil, socket, subprocess, sys, time
from pathlib import Path
import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

def _free_port():
    s = socket.socket(); s.bind(("127.0.0.1", 0)); p = s.getsockname()[1]; s.close(); return p

@pytest.fixture(scope="session")
def pg_dsn(tmp_path_factory):
    live = os.environ.get("KOGAION_TEST_DSN")
    if live:
        dbname = live.split("?", 1)[0].rsplit("/", 1)[-1]
        if not dbname.endswith("_ci"):
            pytest.exit(f"KOGAION_TEST_DSN must name a *_ci database (the db fixture truncates every table), got {dbname!r}", returncode=2)
        yield live  # the kogaion_ci database on the reference server, or any other *_ci database
        return
    initdb, pg_ctl = shutil.which("initdb"), shutil.which("pg_ctl")
    if not (initdb and pg_ctl):
        pytest.skip("postgres binaries not installed")
    d = tmp_path_factory.mktemp("pg"); data, sock = d / "data", d / "sock"; sock.mkdir()
    subprocess.run([initdb, "-D", str(data), "-U", "kog", "-A", "trust", "--no-sync"], check=True, capture_output=True)
    port = _free_port()
    subprocess.run([pg_ctl, "-D", str(data), "-o", f"-p {port} -k {sock} -F", "-l", str(d / "log"), "-w", "start"], check=True, capture_output=True)
    dsn = f"postgresql://kog@127.0.0.1:{port}/postgres"
    try:
        yield dsn
    finally:
        subprocess.run([pg_ctl, "-D", str(data), "-m", "immediate", "stop"], capture_output=True)

@pytest.fixture(scope="session")
def migrated(pg_dsn):
    from api.db import Db
    db = Db(pg_dsn); db.migrate(); return db

@pytest.fixture
def db(migrated):
    yield migrated
    migrated.exec("TRUNCATE labs, problems, aliases, assessments, claims, events, submissions, budgets, reg_budget, worker_heartbeat RESTART IDENTITY CASCADE")

@pytest.fixture
def client(db, pg_dsn):
    from fastapi.testclient import TestClient
    from api.app import create_app
    app = create_app(pg_dsn, db=db)
    with TestClient(app, client=("127.0.0.1", 50000)) as c:
        yield c

def _mk(db, name, role):
    from api.auth import new_key
    key, h = new_key()
    row = db.one("INSERT INTO labs(name,key_hash,role,licence_accepted_at) VALUES (%s,%s,%s,now()) RETURNING id", (name, h, role))
    return {"id": str(row["id"]), "key": key, "headers": {"Authorization": f"Bearer {key}"}}

@pytest.fixture
def maintainer(db): return _mk(db, "maint", "maintainer")
@pytest.fixture
def lab(db): return _mk(db, "lab-one", "lab")
@pytest.fixture
def lab2(db): return _mk(db, "lab-two", "lab")
@pytest.fixture
def worker(db): return _mk(db, "worker", "worker")
