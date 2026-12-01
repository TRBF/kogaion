import io, json, sys
from pathlib import Path
import pytest
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import shared_health as sh

def _with(monkeypatch, payload=None, error=None):
    class R(io.BytesIO):
        def __enter__(self): return self
        def __exit__(self, *a): return False
    def fake(url, timeout=30):
        if error: raise error
        return R(json.dumps(payload).encode())
    monkeypatch.setattr(sh.urllib.request, "urlopen", fake)

def test_ok_idle_worker_is_fine(monkeypatch):
    _with(monkeypatch, {"db": "ok", "queue_depth": 0, "oldest_queued_age_s": 0, "worker_last_seen_s": 90000})
    assert sh.main() == 0

def test_queue_with_recent_worker_is_fine(monkeypatch):
    _with(monkeypatch, {"db": "ok", "queue_depth": 3, "oldest_queued_age_s": 600, "worker_last_seen_s": 60})
    assert sh.main() == 0

def test_queue_waiting_without_worker_fails(monkeypatch):
    _with(monkeypatch, {"db": "ok", "queue_depth": 2, "oldest_queued_age_s": 100, "worker_last_seen_s": 2000})
    assert sh.main() == 1
    _with(monkeypatch, {"db": "ok", "queue_depth": 1, "oldest_queued_age_s": 100, "worker_last_seen_s": None})
    assert sh.main() == 1

def test_stale_queue_and_bad_db_and_unreachable_fail(monkeypatch):
    _with(monkeypatch, {"db": "ok", "queue_depth": 1, "oldest_queued_age_s": 90000, "worker_last_seen_s": 10}); assert sh.main() == 1
    _with(monkeypatch, {"db": "down", "queue_depth": 0, "oldest_queued_age_s": 0, "worker_last_seen_s": None}); assert sh.main() == 1
    _with(monkeypatch, error=OSError("refused")); assert sh.main() == 1

def test_null_fields_from_api_do_not_crash(monkeypatch, capsys):
    _with(monkeypatch, {"db": "ok", "queue_depth": None, "oldest_queued_age_s": None, "worker_last_seen_s": None})
    assert sh.main() == 0 and "OK" in capsys.readouterr().out
