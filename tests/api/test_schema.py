def test_schema_tables_and_view_exist(db):
    names = {r["table_name"] for r in db.all("SELECT table_name FROM information_schema.tables WHERE table_schema='public'")}
    assert {"labs","problems","aliases","assessments","claims","events","submissions","budgets","reg_budget"} <= names
    views = {r["table_name"] for r in db.all("SELECT table_name FROM information_schema.views WHERE table_schema='public'")}
    assert "problem_status" in views
    assert db.one("SELECT 1 AS ok FROM pg_extension WHERE extname='pg_trgm'")["ok"] == 1

def test_migrate_is_idempotent(db):
    db.migrate(); db.migrate()
