"""Contract tests for the shared ledger API (functions/api, TypeScript on Neon Functions), driven over HTTP.

The suite starts a throwaway Postgres cluster (or uses KOGAION_TEST_DSN, which must name a *_ci database), applies the
schema with the function's own migration, starts the API with `node functions/api/bin/serve.ts` once per session, and
talks to it with httpx. Tests see the database directly through the `db` fixture (psycopg) and every table is truncated
after each test. The Python suite is the specification the Node port is checked against; unit tests of the TypeScript
internals (archive bot, extractor, GitHub App) live in tests/functions (vitest)."""
import os, shutil, socket, subprocess, sys, threading, time
from pathlib import Path
import httpx
import psycopg
from psycopg.rows import dict_row
import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
NODE = shutil.which("node")
TRUNCATE = "TRUNCATE labs, source_coverage, problems, aliases, assessments, claims, events, submissions, budgets, reg_budget, worker_heartbeat RESTART IDENTITY CASCADE"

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

def migrate(dsn):
    """Apply the schema the way the service does (functions/api/db.ts, advisory lock included)."""
    if not NODE:
        pytest.skip("node not installed")
    subprocess.run([NODE, str(ROOT / "functions" / "api" / "bin" / "migrate.ts")], check=True, capture_output=True, env={**os.environ, "DATABASE_URL": dsn}, cwd=ROOT)

class Db:
    """Direct database access for the tests (the service itself runs in Node)."""
    def __init__(self, dsn):
        self.dsn = dsn
        self._conn = psycopg.connect(dsn, autocommit=True, row_factory=dict_row)
    def migrate(self):
        migrate(self.dsn)
    def one(self, sql, params=None):
        return self._conn.execute(sql, params).fetchone()
    def all(self, sql, params=None):
        return self._conn.execute(sql, params).fetchall()
    def exec(self, sql, params=None):
        return self._conn.execute(sql, params).rowcount

def try_accept(db, sid):
    """The acceptance rule, as the service applies it (functions/api/routes/submissions.ts tryAccept)."""
    n = db.exec("""UPDATE submissions SET accepted_at=now() WHERE id=%s AND accepted_at IS NULL AND kind='lean'
                   AND build_verdict='pass' AND fidelity_verdict IN ('pass','partial') AND novelty_verdict IS NOT NULL""", (sid,))
    return n == 1

@pytest.fixture(scope="session")
def migrated(pg_dsn):
    migrate(pg_dsn)
    return Db(pg_dsn)

@pytest.fixture
def db(migrated):
    yield migrated
    migrated.exec(TRUNCATE)

@pytest.fixture(scope="session")
def api_url(pg_dsn, migrated):
    """One Node server for the whole session, on a free port, with the test-only hooks enabled."""
    if not NODE:
        pytest.skip("node not installed")
    port = _free_port()
    env = {**os.environ, "DATABASE_URL": pg_dsn, "PORT": str(port), "HOST": "127.0.0.1", "KOGAION_TEST_HOOKS": "1", "KOGAION_GITHUB_USERS_STUB": "1"}
    for k in ("GITHUB_APP_ID", "GITHUB_APP_PRIVATE_KEY", "GITHUB_REPO"):
        env.pop(k, None)   # no archive bot in the contract suite: tests/functions covers it with a fake GitHub
    p = subprocess.Popen([NODE, str(ROOT / "functions" / "api" / "bin" / "serve.ts")], env=env, cwd=ROOT,
                         stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    lines = []
    def pump():
        for line in p.stdout:
            lines.append(line)
    threading.Thread(target=pump, daemon=True).start()
    deadline = time.monotonic() + 30
    while time.monotonic() < deadline:
        if any(l.startswith("listening") for l in lines):
            break
        if p.poll() is not None:
            pytest.exit("API server exited on start:\n" + "".join(lines), returncode=2)
        time.sleep(0.05)
    else:
        p.kill(); pytest.exit("API server did not start:\n" + "".join(lines), returncode=2)
    try:
        yield f"http://127.0.0.1:{port}"
    finally:
        p.terminate()
        try: p.wait(timeout=5)
        except subprocess.TimeoutExpired: p.kill()
        noise = [l for l in lines if "unhandled error" in l]
        if noise:
            sys.stderr.write("API server logged unhandled errors:\n" + "".join(noise))

class _State:
    """`client.app.state.board_ttl = 0` as the original in-process tests wrote it, forwarded to the test hook."""
    def __init__(self, http): object.__setattr__(self, "_http", http)
    def __setattr__(self, k, v):
        if k != "board_ttl": raise AttributeError(k)
        self._http.post("/__test/board_ttl", json={"ttl": v}).raise_for_status()

class _App:
    def __init__(self, http): self.state = _State(http)

class Client(httpx.Client):
    def __init__(self, base_url):
        super().__init__(base_url=base_url, timeout=60)
        self.app = _App(self)

@pytest.fixture
def client(db, api_url):
    with Client(api_url) as c:
        yield c
        c.post("/__test/board_ttl", json={"ttl": 60, "clear": True})   # the board cache is per server, the tests are not

def new_key():
    import base64, hashlib, secrets
    key = base64.urlsafe_b64encode(secrets.token_bytes(32)).decode().rstrip("=")
    return key, hashlib.sha256(key.encode()).hexdigest()

def gh(i, login):
    """A stub GitHub token the test server resolves to user id `i`, login `login` (StubGitHubUsers)."""
    return f"token:{i}:{login}"

def _mk(db, name, role):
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
