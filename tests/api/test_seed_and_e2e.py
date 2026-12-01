import json, subprocess, sys, threading, time
from pathlib import Path
import pytest, uvicorn
ROOT = Path(__file__).resolve().parents[2]

@pytest.fixture
def live_api(db, pg_dsn):
    from api.app import create_app
    app = create_app(pg_dsn, db=db)
    cfg = uvicorn.Config(app, host="127.0.0.1", port=0, log_level="warning", ws="none")
    server = uvicorn.Server(cfg)
    t = threading.Thread(target=server.run, daemon=True); t.start()
    deadline = time.monotonic() + 15
    while not server.started:
        assert t.is_alive() and time.monotonic() < deadline, "uvicorn did not start"
        time.sleep(0.05)
    port = server.servers[0].sockets[0].getsockname()[1]
    try:
        yield f"http://127.0.0.1:{port}"
    finally:
        server.should_exit = True; t.join(timeout=5)
        assert not t.is_alive(), "uvicorn thread still running"

RECS = [{"slug": "kourovka-21-27", "status": "OPEN", "N": 3, "T": 0.1, "lit_verdict": "OPEN (high)", "title": "K 21.27",
         "scout_record": {"statement": "Is every element a product of two derangements in a finite simple transitive group?", "source": "Kourovka 21", "source_type": "Kourovka 21.27 (Burness)"}},
        {"slug": "cand", "status": "CANDIDATE", "scout_record": {"statement": "x" * 20, "source": "s"}},
        {"slug": "old", "status": "ALREADY_SOLVED", "N": 2, "T": 0, "lit_verdict": "SOLVED", "title": "Old",
         "scout_record": {"statement": "Some statement long enough to pass", "source": "erdosproblems.com #999", "source_type": "erdosproblems.com #999"}}]

def _seed(ledger, api, key, aliases, *extra):
    return subprocess.run([sys.executable, "-m", "api.seed_from_ledger", "--ledger", str(ledger), "--api", api, f"--key={key}",  # keys may start with "-"
                           "--aliases", str(aliases), *extra], cwd=ROOT, capture_output=True, text=True)

def test_seed_three_records_and_sync_round_trip(live_api, maintainer, tmp_path, db, monkeypatch):
    ledger = tmp_path / "ledger.jsonl"
    recs = RECS
    ledger.write_text("".join(json.dumps(r) + "\n" for r in recs))
    out = _seed(ledger, live_api, maintainer["key"], tmp_path / "aliases.json")
    assert out.returncode == 0, out.stderr
    assert db.one("SELECT count(*) AS n FROM problems")["n"] == 2
    assert db.one("SELECT status FROM problem_status ps JOIN problems p ON p.id=ps.problem_id WHERE p.source_key='erdos:999'")["status"] == "ALREADY_SOLVED"
    assert db.one("SELECT count(*) AS n FROM assessments")["n"] == 2
    aliases = json.loads((tmp_path / "aliases.json").read_text()); assert set(aliases) == {"kourovka-21-27", "old"}
    # client round trip against the live API with a fresh lab, all state under tmp_path
    monkeypatch.syspath_prepend(str(ROOT / "scripts")); import kogaion_sync as ks
    monkeypatch.setattr(ks, "ROOT", tmp_path)
    for name in ("CONFIG_PATH", "OUTBOX", "REJECTED", "SHARED", "ALIASES", "CLAIMS", "SUBMISSIONS"):
        monkeypatch.setattr(ks, name, tmp_path / ".kogaion" / getattr(ks, name).name)
    monkeypatch.setattr(ks, "SLEEP", lambda s: None)
    assert ks.TRANSPORT is ks._urllib_transport  # the real HTTP path, not a fake
    assert ks.main(["register", "--api", live_api, "--name", "e2e", "--accept-licence"]) == 0
    ks.record_transition(None, recs[0]); ks.record_transition(recs[0], {**recs[0], "status": "IN_PROGRESS"})
    assert ks.main(["sync"]) == 0
    assert db.one("SELECT count(*) AS n FROM live_claims")["n"] == 1
    assert db.one("SELECT count(*) AS n FROM problems")["n"] == 2  # matched by source_key, not duplicated
    lab_aliases = json.loads((tmp_path / ".kogaion" / "aliases.json").read_text())
    assert lab_aliases["kourovka-21-27"] == aliases["kourovka-21-27"]

def test_seed_is_idempotent_by_source_key(live_api, maintainer, tmp_path, db):
    ledger = tmp_path / "ledger.jsonl"; ledger.write_text("".join(json.dumps(r) + "\n" for r in RECS))
    first = _seed(ledger, live_api, maintainer["key"], tmp_path / "a1.json")
    second = _seed(ledger, live_api, maintainer["key"], tmp_path / "a2.json")
    assert first.returncode == 0 and second.returncode == 0, second.stderr
    assert db.one("SELECT count(*) AS n FROM problems")["n"] == 2
    assert json.loads((tmp_path / "a1.json").read_text()) == json.loads((tmp_path / "a2.json").read_text())
    assert "existing" in second.stdout

def test_reseed_without_source_key_uses_existing_aliases(live_api, maintainer, tmp_path, db):
    rec = {"slug": "nokey", "status": "OPEN", "N": 2, "T": 0.2, "lit_verdict": "OPEN (med)", "title": "No key here",
           "scout_record": {"statement": "A statement with no recognisable source key at all", "source": "a private letter"}}
    ledger = tmp_path / "ledger.jsonl"; ledger.write_text(json.dumps(rec) + "\n")
    for _ in range(2):
        out = _seed(ledger, live_api, maintainer["key"], tmp_path / "aliases.json"); assert out.returncode == 0, out.stdout
    assert db.one("SELECT count(*) AS n FROM problems")["n"] == 1

def test_dry_run_posts_and_writes_nothing(tmp_path, db):
    ledger = tmp_path / "ledger.jsonl"; ledger.write_text("".join(json.dumps(r) + "\n" for r in RECS))
    out = _seed(ledger, "http://127.0.0.1:9", "unused", tmp_path / "aliases.json", "--dry-run")  # port 9: nothing listens
    assert out.returncode == 0, out.stderr
    assert not (tmp_path / "aliases.json").exists()
    assert db.one("SELECT count(*) AS n FROM problems")["n"] == 0
    assert "kourovka:21.27" in out.stdout and "erdos:999" in out.stdout and "cand" not in out.stdout

def test_lit_verdict_mapping():
    from api.seed_from_ledger import lit_verdict
    assert lit_verdict({"status": "ALREADY_SOLVED", "lit_verdict": "SOLVED: x"}) == "already_solved"
    assert lit_verdict({"status": "KNOWN_RESULT", "lit_verdict": "OPEN (high)"}) == "known"
    assert lit_verdict({"status": "OPEN", "lit_verdict": "OPEN (med-high). Kourovka"}) == "open"
    assert lit_verdict({"status": "AMBIGUOUS", "lit_verdict": "AMBIGUOUS: exact"}) == "ambiguous"
    assert lit_verdict({"status": "OPEN", "lit_verdict": "(high) only"}) == "high"
    assert lit_verdict({"status": "OPEN"}) is None and lit_verdict({"status": "OPEN", "lit_verdict": "(): x"}) is None

def test_seed_takes_key_from_env_when_flag_omitted(tmp_path, db):
    import os
    ledger = tmp_path / "ledger.jsonl"; ledger.write_text("".join(json.dumps(r) + "\n" for r in RECS))
    env = {**os.environ, "KOGAION_MAINTAINER_KEY": "from-env"}
    out = subprocess.run([sys.executable, "-m", "api.seed_from_ledger", "--ledger", str(ledger), "--api", "http://127.0.0.1:9",
                          "--aliases", str(tmp_path / "aliases.json"), "--dry-run"], cwd=ROOT, capture_output=True, text=True, env=env)
    assert out.returncode == 0, out.stderr
    env.pop("KOGAION_MAINTAINER_KEY")
    out = subprocess.run([sys.executable, "-m", "api.seed_from_ledger", "--ledger", str(ledger), "--api", "http://127.0.0.1:9",
                          "--aliases", str(tmp_path / "aliases.json"), "--dry-run"], cwd=ROOT, capture_output=True, text=True, env=env)
    assert out.returncode == 2 and "KOGAION_MAINTAINER_KEY" in out.stderr

def test_dockerfile_runs_unprivileged_with_healthcheck():
    df = (ROOT / "api" / "Dockerfile").read_text()
    users = [l.split()[1] for l in df.splitlines() if l.startswith("USER ")]
    assert users and users[-1] not in ("root", "0")
    hc = [l for l in df.splitlines() if l.startswith("HEALTHCHECK")]
    assert hc and "/health" in df and "curl" not in df
