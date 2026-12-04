"""scripts/merge_discovery.py main(root): merge-time T cap (no digit-bearing target_size -> T <= 0.1), scout
kill_reason -> discovery/rejected.jsonl instead of a ledger record, FLAG- -> SKIPPED preserved (ORCHESTRATOR §2,
scout.md; change C-14)."""
import json, sys
from pathlib import Path
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import kogaion_sync as ks  # noqa: E402


@pytest.fixture
def lab(tmp_path, monkeypatch):
    """A lab at tmp_path: empty ledger.jsonl, discovery/ dir, every ledger/kogaion_sync path re-anchored
    (as tests/test_ledger_upsert.py does) so the real checkout is never touched."""
    import ledger as mod
    monkeypatch.setattr(ks, "ROOT", tmp_path)
    for name, fn in (("CONFIG_PATH", "lab.toml"), ("OUTBOX", "outbox.jsonl"), ("REJECTED", "outbox.rejected.jsonl"),
                     ("SHARED", "shared.json"), ("ALIASES", "aliases.json"), ("CLAIMS", "claims.json"),
                     ("SUBMISSIONS", "submissions.json")):
        monkeypatch.setattr(ks, name, tmp_path / ".kogaion" / fn)
    monkeypatch.setattr(mod, "ROOT", str(tmp_path))
    monkeypatch.setattr(mod, "LEDGER", str(tmp_path / "ledger.jsonl"))
    monkeypatch.setattr(mod, "STATUS", str(tmp_path / "STATUS.md"))
    (tmp_path / "ledger.jsonl").write_text("")
    (tmp_path / "discovery").mkdir()
    import merge_discovery  # imported after the paths are re-anchored; must expose main(root)
    return tmp_path, merge_discovery


def _scout(**over):
    r = dict(slug="toy-problem", title="Toy problem", source_type="arXiv workshop", N_estimate=3, T_estimate=0.3,
             kill_reason=None)
    r.update(over)
    return r


def _run(lab, records):
    tmp_path, md = lab
    (tmp_path / "discovery" / "x.json").write_text(json.dumps(records))
    md.main(tmp_path)
    return [json.loads(l) for l in (tmp_path / "ledger.jsonl").read_text().splitlines() if l.strip()]


def _rejected(tmp_path):
    p = tmp_path / "discovery" / "rejected.jsonl"
    if not p.exists():
        return []
    return [json.loads(l) for l in p.read_text().splitlines() if l.strip()]


def test_no_target_size_caps_t_at_0_1(lab):
    lines = _run(lab, [_scout()])
    assert len(lines) == 1
    assert lines[0]["status"] == "CANDIDATE" and lines[0]["T"] == 0.1


def test_counted_target_size_keeps_scout_t(lab):
    lines = _run(lab, [_scout(target_size="C(20,10)=184756 subsets")])
    assert len(lines) == 1
    assert lines[0]["status"] == "CANDIDATE" and lines[0]["T"] == 0.3


def test_target_size_without_digit_caps_t_at_0_1(lab):
    lines = _run(lab, [_scout(target_size="many")])
    assert len(lines) == 1
    assert lines[0]["status"] == "CANDIDATE" and lines[0]["T"] == 0.1


def test_kill_reason_goes_to_rejected_not_ledger(lab):
    tmp_path, _ = lab
    lines = _run(lab, [_scout(target_size="C(20,10)=184756 subsets", kill_reason="no finite handle")])
    assert lines == []
    rej = _rejected(tmp_path)
    assert len(rej) == 1
    assert rej[0]["kill_reason"] == "no finite handle" and rej[0]["slug"] == "toy-problem"
    assert rej[0]["discovery_file"] == "x"


def test_flag_prefix_is_skipped(lab):
    tmp_path, _ = lab
    lines = _run(lab, [_scout(slug="FLAG-toy-problem", target_size="C(20,10)=184756 subsets",
                              last_known_status="solved 2025")])
    assert len(lines) == 1
    assert lines[0]["status"] == "SKIPPED" and lines[0]["slug"] == "flag-toy-problem"
    assert _rejected(tmp_path) == []


def test_live_killed_and_flagged_counted_separately(lab, capsys):
    tmp_path, _ = lab
    lines = _run(lab, [
        _scout(slug="live-one", target_size="2^20=1048576 vectors"),
        _scout(slug="dead-one", kill_reason="likely solved"),
        _scout(slug="FLAG-old-one", last_known_status="solved"),
    ])
    assert sorted((l["slug"], l["status"]) for l in lines) == [("flag-old-one", "SKIPPED"), ("live-one", "CANDIDATE")]
    assert [r["slug"] for r in _rejected(tmp_path)] == ["dead-one"]
    out = capsys.readouterr().out
    assert "1 new candidates" in out and "1 skipped-as-solved" in out and "1 killed by scout" in out
