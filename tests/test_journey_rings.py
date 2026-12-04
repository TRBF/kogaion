import pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import journey  # noqa: E402


def L(slug, **kw):
    kw["slug"] = slug
    return kw


MEUNIER = [
    L("m", status="CANDIDATE", note="discovered by scout", t="2026-11-27T14:58:09+00:00", source_short="AIM list"),
    L("m", status="LITCHECK", note="lit-check batch 3 dispatched", t="2026-11-27T18:07:18+00:00"),
    L("m", status="IN_PROGRESS", note="lit-check done. Dispatching computer", t="2026-11-27T18:17:24+00:00"),
    L("m", status="UNVERIFIED", note="Computer round done. Dispatching verifier", t="2026-11-27T20:59:00+00:00"),
    L("m", note="Solver 01 (HM) claims full proof", t="2026-11-27T21:38:00+00:00"),
    L("m", note="Verifier V3: CORRECT", t="2026-11-27T21:41:00+00:00"),
    L("m", note="SESSION SHUTDOWN 2026-11-27", t="2026-11-27T22:46:00+00:00"),
    L("m", status="PARTIAL", note="Verifier V2 CORRECT -> PARTIAL", t="2026-11-30T22:25:00+00:00"),
    L("m", note="write-up written", t="2026-11-30T22:34:00+00:00"),
    L("m", inflight="x"),  # bookkeeping line: no note, no status
]


def test_draw_kind_collapses_lit_and_session():
    assert journey.draw_kind("scout") == "lit"
    assert journey.draw_kind("litcheck") == "lit"
    assert journey.draw_kind("novelty") == "lit"
    assert journey.draw_kind("session") == "break"
    assert journey.draw_kind("verify") == "verify"
    assert journey.draw_kind("nonsense") == "other"


def test_export_events_follow_history_indices_and_carry_status():
    rec = {"slug": "m", "status": "PARTIAL", "verification_level": "6.1 MATCHES; 6.2 NEW; 6.3 3/3 CORRECT; 6.4 none"}
    j = journey.export_journey("m", MEUNIER, rec)
    ev = j["events"]
    assert [e["kind"] for e in ev] == ["lit", "lit", "lit", "compute", "solve", "verify", "break", "verify", "writeup"]
    assert [e["h"] for e in ev] == list(range(9))          # one per note line, in order
    assert [e["status"] for e in ev] == ["CANDIDATE", "LITCHECK", "IN_PROGRESS", "UNVERIFIED", "UNVERIFIED",
                                         "UNVERIFIED", "UNVERIFIED", "PARTIAL", "PARTIAL"]
    assert ev[0]["t"] == "2026-11-27T14:58:09+00:00"
    assert j["ladder"] == {"6.1": "done", "6.2": "done", "6.3": "done", "6.4": "none"}


def test_rings_split_on_status_change_and_lock_finished_problem():
    rec = {"slug": "m", "status": "PARTIAL"}
    r = journey.export_journey("m", MEUNIER, rec)["rings"]
    assert [(x["status"], x["from"], x["to"]) for x in r] == [
        ("CANDIDATE", 0, 1), ("LITCHECK", 1, 2), ("IN_PROGRESS", 2, 3), ("UNVERIFIED", 3, 7), ("PARTIAL", 7, 9)]
    assert all(x["locked"] for x in r)


def test_live_problem_has_exactly_one_unlocked_last_ring():
    lines = MEUNIER[:7]  # ends while UNVERIFIED
    rec = {"slug": "m", "status": "UNVERIFIED"}
    r = journey.export_journey("m", lines, rec)["rings"]
    assert [x["locked"] for x in r] == [True, True, True, False]
    assert r[-1]["status"] == "UNVERIFIED"


def test_status_only_promotion_adds_an_empty_final_ring():
    lines = [L("p", status="OPEN", note="lit-check done", t="2026-12-01T00:00:00+00:00"),
             L("p", status="STALLED", t="2026-12-02T00:00:00+00:00")]
    j = journey.export_journey("p", lines, {"slug": "p", "status": "STALLED"})
    assert len(j["events"]) == 1
    assert j["rings"] == [{"status": "OPEN", "from": 0, "to": 1, "locked": True},
                          {"status": "STALLED", "from": 1, "to": 1, "locked": True}]


def test_single_line_problem():
    lines = [L("c", status="CANDIDATE", note="discovered by scout", t="2026-12-01T00:00:00+00:00")]
    j = journey.export_journey("c", lines, {"slug": "c", "status": "CANDIDATE"})
    assert j["events"] == [{"t": "2026-12-01T00:00:00+00:00", "kind": "lit", "status": "CANDIDATE", "h": 0}]
    assert j["rings"] == [{"status": "CANDIDATE", "from": 0, "to": 1, "locked": False}]
    assert j["ladder"] == {"6.1": "unknown", "6.2": "unknown", "6.3": "unknown", "6.4": "unknown"}


def test_other_slugs_are_ignored_and_whitespace_notes_count_in_history():
    lines = [L("a", status="OPEN", note="   ", t="t1"),   # ledger.load() keeps it in history; it is not an event
             L("b", status="OPEN", note="unrelated", t="t2"),
             L("a", note="Verifier 1: CORRECT", t="t3")]
    j = journey.export_journey("a", lines, {"slug": "a", "status": "OPEN"})
    assert [(e["kind"], e["h"]) for e in j["events"]] == [("verify", 1)]


import json
import ledger  # noqa: E402


def test_export_site_writes_journey_for_every_problem(tmp_path, monkeypatch):
    led = tmp_path / "ledger.jsonl"
    led.write_text("\n".join(json.dumps(l) for l in MEUNIER + [
        L("c", status="CANDIDATE", note="discovered by scout", t="2026-12-01T00:00:00+00:00")]) + "\n")
    monkeypatch.setattr(ledger, "LEDGER", str(led))
    out = tmp_path / "ledger.json"
    ledger.export_site(path=str(out))
    data = json.loads(out.read_text())
    by = {p["slug"]: p for p in data["problems"]}
    assert set(by) == {"m", "c"}
    jm = by["m"]["journey"]
    assert [e["kind"] for e in jm["events"]][:3] == ["lit", "lit", "lit"]
    assert jm["rings"][-1] == {"status": "PARTIAL", "from": 7, "to": 9, "locked": True}
    assert by["m"]["history"][jm["events"][5]["h"]]["note"] == "Verifier V3: CORRECT"   # h indexes history
    assert by["c"]["journey"]["rings"] == [{"status": "CANDIDATE", "from": 0, "to": 1, "locked": False}]
