"""ledger.py upsert refuses a status whose required fields (ledger.REQUIRED) are missing or invalid, writes nothing
on refusal, and STATUS.md lists owed formalizations under FORMALIZATION DUE (ORCHESTRATOR §6, §6.4; change C-12)."""
import datetime, json, sys
from pathlib import Path
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import kogaion_sync as ks  # noqa: E402

_KS_PATHS = ("ROOT", "CONFIG_PATH", "OUTBOX", "REJECTED", "SHARED", "ALIASES", "CLAIMS", "SUBMISSIONS")


@pytest.fixture
def ledger(tmp_path, monkeypatch):
    """Point scripts/ledger.py and every kogaion_sync path at tmp_path (as tests/test_kogaion_sync.py::_ledger_at)."""
    import ledger as mod
    for name in _KS_PATHS:
        monkeypatch.setattr(ks, name, getattr(ks, name))
    monkeypatch.setattr(ks, "ROOT", tmp_path)
    for name, fn in (("CONFIG_PATH", "lab.toml"), ("OUTBOX", "outbox.jsonl"), ("REJECTED", "outbox.rejected.jsonl"),
                     ("SHARED", "shared.json"), ("ALIASES", "aliases.json"), ("CLAIMS", "claims.json"),
                     ("SUBMISSIONS", "submissions.json")):
        monkeypatch.setattr(ks, name, tmp_path / ".kogaion" / fn)
    monkeypatch.setattr(mod, "ROOT", str(tmp_path))
    monkeypatch.setattr(mod, "LEDGER", str(tmp_path / "ledger.jsonl"))
    monkeypatch.setattr(mod, "STATUS", str(tmp_path / "STATUS.md"))
    return mod


OPEN_NO_NEXT = {"slug": "toy", "status": "OPEN", "N": 3, "T": 0.2, "lit_verdict": "OPEN (high)", "note": "x"}
OPEN = {**OPEN_NO_NEXT, "next_step": "computer on statement.md -> compute/report.md"}


def _lines(tmp_path):
    return [json.loads(l) for l in (tmp_path / "ledger.jsonl").read_text().splitlines() if l.strip()]


def _refused(ledger, capsys, obj, **kw):
    with pytest.raises(SystemExit) as e:
        ledger.upsert(dict(obj), **kw)
    assert e.value.code == 2
    return capsys.readouterr().err


def test_open_without_next_step_is_refused_and_nothing_written(ledger, tmp_path, capsys):
    err = _refused(ledger, capsys, OPEN_NO_NEXT)
    assert "next_step" in err
    assert not (tmp_path / "ledger.jsonl").exists()


def test_open_with_next_step_writes_one_line(ledger, tmp_path):
    ledger.upsert(dict(OPEN))
    lines = _lines(tmp_path)
    assert len(lines) == 1 and lines[0]["slug"] == "toy" and lines[0]["status"] == "OPEN"
    assert "forced" not in lines[0]


def test_stalled_needs_revisit_if_and_best_partial_unless_forced(ledger, tmp_path, capsys):
    ledger.upsert(dict(OPEN))
    stalled = {"slug": "toy", "status": "STALLED", "note": "x", "stall_reason": "BUDGET"}
    err = _refused(ledger, capsys, stalled)
    assert "revisit_if" in err and "best_partial" in err
    assert len(_lines(tmp_path)) == 1
    ledger.upsert(dict(stalled), force=True)
    lines = _lines(tmp_path)
    assert len(lines) == 2 and lines[1]["status"] == "STALLED" and lines[1]["forced"] is True


def test_note_only_upsert_on_open_record_writes(ledger, tmp_path):
    ledger.upsert(dict(OPEN))
    ledger.upsert({"slug": "toy", "note": "verifier 1 CORRECT"})
    lines = _lines(tmp_path)
    assert len(lines) == 2 and lines[1]["note"] == "verifier 1 CORRECT" and "status" not in lines[1]


def test_solved_formal_requires_lean_yes(ledger, tmp_path, capsys):
    ledger.upsert(dict(OPEN))
    err = _refused(ledger, capsys, {"slug": "toy", "status": "SOLVED_FORMAL", "note": "x", "result_summary": "s",
                                    "verification_level": "v", "novelty": "new", "lean": "partial"})
    assert "lean: yes" in err
    assert len(_lines(tmp_path)) == 1


def test_partial_rejects_unknown_novelty(ledger, tmp_path, capsys):
    ledger.upsert(dict(OPEN))
    err = _refused(ledger, capsys, {"slug": "toy", "status": "PARTIAL", "note": "x", "result_summary": "s",
                                    "verification_level": "v", "novelty": "unknown: not rechecked", "lean": "pending"})
    assert "novelty" in err
    assert len(_lines(tmp_path)) == 1


def test_upsert_many_writes_nothing_when_any_object_is_refused(ledger, tmp_path, capsys):
    bad_stalled = {"slug": "toy", "status": "STALLED", "note": "x", "stall_reason": "BUDGET"}
    with pytest.raises(SystemExit) as e:
        ledger.upsert_many([dict(OPEN), bad_stalled])
    assert e.value.code == 2
    assert "revisit_if" in capsys.readouterr().err
    assert not (tmp_path / "ledger.jsonl").exists()


def _write_partial(tmp_path, lean, days_old):
    t = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=days_old)).isoformat(timespec="seconds")
    rec = {"slug": "toy", "status": "PARTIAL", "t": t, "note": "x", "title": "Toy", "N": 3, "T": 0.2,
           "result_summary": "s", "verification_level": "v", "novelty": "new", "lean": lean}
    (tmp_path / "ledger.jsonl").write_text(json.dumps(rec) + "\n")


def test_status_lists_stale_pending_lean_under_formalization_due(ledger, tmp_path, capsys):
    _write_partial(tmp_path, "pending", days_old=10)
    ledger.status()
    txt = (tmp_path / "STATUS.md").read_text()
    assert "FORMALIZATION DUE" in txt
    due = txt.split("FORMALIZATION DUE", 1)[1].split("\n## ", 1)[0]
    assert "**toy**" in due and "lean: pending" in due


def test_status_omits_formalization_due_when_lean_yes(ledger, tmp_path, capsys):
    _write_partial(tmp_path, "yes", days_old=10)
    ledger.status()
    txt = (tmp_path / "STATUS.md").read_text()
    assert "FORMALIZATION DUE" not in txt
