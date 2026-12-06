def test_schema_tables_and_view_exist(db):
    names = {r["table_name"] for r in db.all("SELECT table_name FROM information_schema.tables WHERE table_schema='public'")}
    assert {"labs","problems","aliases","assessments","claims","events","submissions","budgets","reg_budget"} <= names
    views = {r["table_name"] for r in db.all("SELECT table_name FROM information_schema.views WHERE table_schema='public'")}
    assert "problem_status" in views
    assert db.one("SELECT 1 AS ok FROM pg_extension WHERE extname='pg_trgm'")["ok"] == 1

def _counts(db):
    return {k: db.one(q)["n"] for k, q in (
        ("tables", "SELECT count(*) AS n FROM information_schema.tables WHERE table_schema='public' AND table_type='BASE TABLE'"),
        ("views", "SELECT count(*) AS n FROM information_schema.views WHERE table_schema='public'"),
        ("indexes", "SELECT count(*) AS n FROM pg_indexes WHERE schemaname='public'"))}

def test_migrate_is_idempotent(db):
    before = _counts(db)
    db.migrate(); db.migrate()
    assert _counts(db) == before and before["tables"] >= 10

def test_lookup_indexes_exist(db):
    idx = {r["indexdef"].split(" ON ", 1)[1] for r in db.all("SELECT indexdef FROM pg_indexes WHERE schemaname='public'")}
    for want in ("public.claims USING btree (problem_id)", "public.claims USING btree (lab_id)",
                 "public.events USING btree (problem_id, received_at DESC)", "public.submissions USING btree (problem_id)",
                 "public.submissions USING btree (worker_state, created_at)"):
        assert want in idx, want

MIGRATE_LOCK = 727272   # functions/api/db.ts

def test_migrate_waits_for_the_advisory_lock(db, pg_dsn):
    import threading, time, psycopg
    with psycopg.connect(pg_dsn, autocommit=True) as other:
        other.execute("SELECT pg_advisory_lock(%s)", (MIGRATE_LOCK,))
        t = threading.Thread(target=db.migrate, daemon=True); t.start()
        time.sleep(0.5)
        assert t.is_alive(), "migrate must block while another replica holds the lock"
        other.execute("SELECT pg_advisory_unlock(%s)", (MIGRATE_LOCK,))
        t.join(timeout=10)
        assert not t.is_alive()

def test_migrate_upgrades_legacy_bare_fail_build_verdicts(client, db, lab):
    """A database from before the fail:<reason> vocabulary may hold build_verdict='fail'; re-adding the CHECK would
    then abort the whole migration. migrate() first rewrites those rows to 'fail:build'."""
    from tests.api.test_claims_events import _problem
    from tests.api.test_submissions import _submit
    sid = _submit(client, lab, _problem(client, lab)).json()["submission_id"]
    db.exec("ALTER TABLE submissions DROP CONSTRAINT submissions_build_verdict_check")
    db.exec("UPDATE submissions SET build_verdict='fail' WHERE id=%s", (sid,))
    db.migrate()
    assert db.one("SELECT build_verdict FROM submissions WHERE id=%s", (sid,))["build_verdict"] == "fail:build"

def test_github_identity_columns_exist(db):
    cols = {r["column_name"]: r["data_type"] for r in db.all(
        "SELECT column_name, data_type FROM information_schema.columns WHERE table_name='labs'")}
    assert cols["github_id"] == "bigint" and cols["github_login"] == "text" and cols["github_avatar"] == "text"
    assert cols["github_linked_at"] == "timestamp with time zone"
    idx = {r["indexdef"].split(" ON ", 1)[1] for r in db.all("SELECT indexdef FROM pg_indexes WHERE schemaname='public'")}
    assert "public.labs USING btree (github_id)" in idx
