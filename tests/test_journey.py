import json, os, pathlib, re, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import ledger  # noqa: E402


def write_ledger(tmp_path, lines):
    p = tmp_path / "ledger.jsonl"
    p.write_text("\n".join(json.dumps(l) for l in lines) + "\n")
    return str(p)


def test_load_events_keeps_per_line_status_and_skips_bad_lines(tmp_path, capsys):
    p = write_ledger(tmp_path, [
        {"slug": "x", "status": "CANDIDATE", "note": "discovered by scout", "t": "2026-11-27T14:58:09+00:00"},
        {"slug": "x", "note": "Verifier 1: CORRECT", "t": "2026-11-27T18:05:00+00:00"},
        {"slug": "x", "status": "PARTIAL", "t": "2026-11-27T18:44:00+00:00"},
    ])
    with open(p, "a") as f:
        f.write("{not json\n")
    ev = ledger.load_events(p)
    assert [e.get("status") for e in ev] == ["CANDIDATE", None, "PARTIAL"]
    assert ev[1]["note"] == "Verifier 1: CORRECT"
    assert "malformed line 4" in capsys.readouterr().err
