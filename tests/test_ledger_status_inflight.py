"""ORCHESTRATOR §8: STATUS.md shows the in-flight dispatch register and per-record round / next_step.

status() must render every `inflight` entry (slug, role, started, retry, out) with no datetime
arithmetic, so a bogus or missing `started` can never brick `ledger.py status` (and with it the resume
procedure). The active queue carries `round` and `next_step`: after a restart the orchestrator resumes
from STATUS.md, never from a hand-written RESUME.md.
"""
import json
import pathlib
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import ledger  # noqa: E402

INFLIGHT = [{"role": "verifier", "out": "problems/x/verification.md", "started": "bogus", "retry": 1}]


@pytest.fixture
def lab(tmp_path, monkeypatch):
    """Point ledger.py at an empty temp lab: no ledger, no site/, no .kogaion/lab.toml (shared sync is a no-op)."""
    monkeypatch.setattr(ledger, "ROOT", str(tmp_path))
    monkeypatch.setattr(ledger, "LEDGER", str(tmp_path / "ledger.jsonl"))
    monkeypatch.setattr(ledger, "STATUS", str(tmp_path / "STATUS.md"))
    return tmp_path


def append(lab, *recs):
    """Raw ledger lines, bypassing the upsert field gate (that gate has its own tests)."""
    with open(lab / "ledger.jsonl", "a") as f:
        for r in recs:
            f.write(json.dumps({"t": "2026-12-04T00:00:00+00:00", **r}) + "\n")


def section(text, heading_prefix):
    """Lines of STATUS.md under the first '## ' heading starting with heading_prefix, up to the next heading."""
    lines = text.splitlines()
    starts = [i for i, l in enumerate(lines) if l.startswith(heading_prefix)]
    assert starts, f"{heading_prefix!r} missing from STATUS.md:\n{text}"
    body = []
    for line in lines[starts[0] + 1:]:
        if line.startswith("## "):
            break
        body.append(line)
    return body


def table_rows(body):
    return [l for l in body if l.startswith("| ") and not l.startswith("| slug") and not l.startswith("|---")]


def test_upsert_with_inflight_renders_table_and_bogus_started_does_not_raise(lab):
    # Through the real upsert gate: an UNVERIFIED record with its mandatory fields and a dispatched verifier.
    ledger.upsert({"slug": "x", "status": "UNVERIFIED", "title": "X", "N": 3, "T": 0.5,
                   "claimed_result": "full proof of X", "claim_type": "FULL_PROOF",
                   "claim_files": "problems/x/attempts/attempt_r1_a.md", "next_step": "verify (§6.3)",
                   "note": "round 1 closed: VERIFY", "inflight": INFLIGHT})
    ledger.status()  # must not raise on an unparseable `started`
    body = section((lab / "STATUS.md").read_text(), "## In flight")
    assert any(l.startswith("| slug | role | started | retry | out |") for l in body)
    rows = table_rows(body)
    assert len(rows) == 1
    assert "| verifier |" in rows[0] and "| bogus |" in rows[0] and "| 1 |" in rows[0]
    assert "problems/x/verification.md" in rows[0]
    assert "_none_" not in "\n".join(body)


def test_bookkeeping_upsert_clears_inflight_to_none(lab):
    append(lab, {"slug": "x", "status": "UNVERIFIED", "title": "X", "N": 3, "T": 0.5, "inflight": INFLIGHT})
    ledger.upsert({"slug": "x", "inflight": []})  # §8 bookkeeping upsert: slug + inflight only, no note needed
    ledger.status()
    body = section((lab / "STATUS.md").read_text(), "## In flight")
    assert "_none_" in body
    assert table_rows(body) == []


def test_one_row_per_agent_sorted_by_slug(lab):
    append(lab,
           {"slug": "b", "status": "IN_PROGRESS", "title": "B", "N": 4, "T": 0.4, "round": 1,
            "inflight": [{"role": "computer", "out": "problems/b/compute/report.md", "started": "2026-12-04T10:00:00Z", "retry": 0},
                         {"role": "solver", "out": "problems/b/attempts/attempt_r1_a.md", "started": "2026-12-04T10:00:00Z", "retry": 0}]},
           {"slug": "a", "status": "UNVERIFIED", "title": "A", "N": 2, "T": 0.9,
            "inflight": [{"role": "verifier", "out": "problems/a/verification.md", "started": "2026-12-04T09:00:00Z", "retry": 2}]})
    ledger.status()
    rows = table_rows(section((lab / "STATUS.md").read_text(), "## In flight"))
    assert [r.split(" | ")[0].lstrip("| ") for r in rows] == ["a", "b", "b"]
    assert any("| solver |" in r for r in rows) and any("| computer |" in r for r in rows)
    assert any("| 2 |" in r for r in rows)


def test_malformed_inflight_entries_do_not_brick_status(lab):
    # Hand-edited or truncated entries (a string, an entry with no fields, a missing `started`) still regenerate STATUS.md.
    append(lab,
           {"slug": "y", "status": "OPEN", "title": "Y", "N": 1, "T": 0.1, "inflight": ["garbage", {}]},
           {"slug": "z", "status": "OPEN", "title": "Z", "N": 1, "T": 0.1, "inflight": [{"role": "solver"}]},
           {"slug": "w", "status": "OPEN", "title": "W", "N": 1, "T": 0.1, "inflight": None})
    ledger.status()
    s = (lab / "STATUS.md").read_text()
    assert "## In flight" in s and "## Counts per status" in s
    rows = table_rows(section(s, "## In flight"))
    assert any(r.startswith("| z | solver |") for r in rows)


def test_in_flight_sits_between_questions_and_counts(lab):
    append(lab, {"slug": "z", "status": "OPEN", "title": "Z", "N": 1, "T": 0.2,
                 "blocked_on_human": "verifier died twice (retry 2): OOM in Mathlib build", "inflight": []})
    ledger.status()
    s = (lab / "STATUS.md").read_text()
    q, i, c = s.index("QUESTIONS FOR THE HUMAN"), s.index("## In flight"), s.index("## Counts per status")
    assert q < i < c


def test_active_queue_shows_round_and_next_step(lab):
    append(lab,
           {"slug": "p", "status": "IN_PROGRESS", "title": "P", "N": 3, "T": 0.6, "round": 2, "critiqued": 1,
            "next_step": "close round 2: dispatch critic"},
           {"slug": "q", "status": "OPEN", "title": "Q", "N": 2, "T": 0.3})
    ledger.status()
    body = section((lab / "STATUS.md").read_text(), "## Active queue")
    header = next(l for l in body if l.startswith("| slug |"))
    cols = [c.strip().replace("_", " ") for c in header.strip().strip("|").split("|")]
    assert "round" in cols and "next step" in cols
    sep = body[body.index(header) + 1]
    assert sep.count("---") == len(cols)  # separator row matches the widened header
    p = next(l for l in body if l.startswith("| p "))
    q = next(l for l in body if l.startswith("| q "))
    pcells = [c.strip() for c in p.strip().strip("|").split("|")]
    assert pcells[cols.index("round")] == "2"
    assert pcells[cols.index("next step")] == "close round 2: dispatch critic"
    assert q.count("|") == header.count("|")  # unset round / next_step print as empty cells, not missing ones
