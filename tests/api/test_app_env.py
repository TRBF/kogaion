import pytest

class FakeDb:
    def __init__(self, dsn):
        self.dsn = dsn

@pytest.fixture
def app_mod(monkeypatch):
    import api.app as m   # imported here, after conftest has put the repo root on sys.path (as the other API tests do)
    monkeypatch.setattr(m, "Db", FakeDb)
    for v in ("DATABASE_URL", "NEON_DSN"):
        monkeypatch.delenv(v, raising=False)
    return m

def test_create_app_reads_database_url(app_mod, monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "postgresql://u@db.example:5432/kogaion?sslmode=require")
    assert app_mod.create_app(github=object()).state.db.dsn == "postgresql://u@db.example:5432/kogaion?sslmode=require"

def test_database_url_wins_over_deprecated_neon_dsn(app_mod, monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "postgresql://new/kogaion")
    monkeypatch.setenv("NEON_DSN", "postgresql://old/kogaion")
    assert app_mod.create_app(github=object()).state.db.dsn == "postgresql://new/kogaion"

def test_neon_dsn_still_accepted_with_a_deprecation_warning(app_mod, monkeypatch):
    monkeypatch.setenv("NEON_DSN", "postgresql://old/kogaion")
    with pytest.warns(DeprecationWarning, match="DATABASE_URL"):
        app = app_mod.create_app(github=object())
    assert app.state.db.dsn == "postgresql://old/kogaion"

def test_missing_database_url_names_the_variable(app_mod):
    with pytest.raises(RuntimeError, match="DATABASE_URL"):
        app_mod.create_app(github=object())

def test_explicit_dsn_argument_still_wins(app_mod, monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "postgresql://env/kogaion")
    assert app_mod.create_app("postgresql://arg/kogaion", github=object()).state.db.dsn == "postgresql://arg/kogaion"
