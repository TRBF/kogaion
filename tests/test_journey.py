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

import journey  # noqa: E402


def test_classify_real_note_openings():
    cases = {
        "discovered by scout": "scout",
        "Scout flagged as apparently solved": "scout",
        "Proof written by scout, not yet checked": "scout",
        "lit-check batch 1 dispatched": "litcheck",
        "lit-check done. Source: Behague": "litcheck",
        "Novelty check done (NEW)": "novelty",
        "Solver 02 (recursive/probabilistic) PARTIAL": "solve",
        "round-1 critique: three gaps": "verify",
        "Round 2 complete, no counterexample": "solve",
        "Computer round done: n<=10 exhaustive": "compute",
        "computation round done; SAT n=8..13 UNSAT": "compute",
        "GAP round done: 6 groups": "compute",
        "DRAT-instance verifier CORRECT": "compute",
        "Verifier 1: CORRECT (95%)": "verify",
        "Lemma verifier A: CORRECT": "verify",
        "verification complete 3/3": "verify",
        "Promoted to PARTIAL. Lemma verifier B: CORRECT": "promote",
        "upgraded to SOLVED_FORMAL": "promote",
        "writeup.tex + writeup.pdf (11 pages)": "writeup",
        "Lean done: 0 sorry": "lean",
        "6.4 complete for the finite part": "lean",
        "Formalizer dispatched": "lean",
        "SESSION SHUTDOWN: Lean formalizer stopped": "session",
        "2026-11-30 session: resumed": "session",
        "ledger bookkeeping": "session",
        "ledger lint fix": "session",
        "merged from external PR #2": "session",
        "n=195 undecided after 3 rounds": "other",
    }
    for note, kind in cases.items():
        assert journey.classify(note) == kind, note
