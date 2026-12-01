import os, shutil, socket, subprocess, sys, time
from pathlib import Path
import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

def _free_port():
    s = socket.socket(); s.bind(("127.0.0.1", 0)); p = s.getsockname()[1]; s.close(); return p

@pytest.fixture(scope="session")
def pg_dsn(tmp_path_factory):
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
    migrated.exec("TRUNCATE labs, problems, aliases, assessments, claims, events, submissions, budgets, reg_budget RESTART IDENTITY CASCADE")
