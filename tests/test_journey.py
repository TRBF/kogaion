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


def test_parse_ladder_full_text():
    vl = ("6.1 fidelity CORRECT (Behague Q5 as stated); 6.2 novelty: values and lift-based attack NEW, "
          "covering lemma = standard; 6.3: certificate verifier CORRECT (~95%) + two independent lemma "
          "verifiers CORRECT; 6.4 Lean formalization in progress")
    assert journey.parse_ladder(vl) == {'6.1': 'done', '6.2': 'done', '6.3': 'done', '6.4': 'partial'}


def test_parse_ladder_not_attempted_and_missing():
    vl = "6.1 fidelity MATCHES; 6.2 novelty NEW; 6.3: one verifier CORRECT; 6.4 not attempted"
    assert journey.parse_ladder(vl)['6.4'] == 'none'
    assert journey.parse_ladder("6.1 fidelity MATCHES") == {'6.1': 'done', '6.2': 'unknown', '6.3': 'unknown', '6.4': 'unknown'}
    assert journey.parse_ladder(None) == {k: 'unknown' for k in ('6.1', '6.2', '6.3', '6.4')}


def test_parse_ladder_shared_ledger_reproof_counts_as_novelty_done():
    vl = "shared ledger: Lean kernel build pass (x); fidelity pass; novelty independent_reproof; theorems: T"
    assert journey.parse_ladder(vl) == {'6.1': 'done', '6.2': 'done', '6.3': 'unknown', '6.4': 'done'}


def test_parse_ladder_shared_ledger_form():
    vl = ("shared ledger: Lean kernel build pass (leanprover/lean4:v4.37.0-rc1; axioms ['propext']); "
          "fidelity partial; novelty new; theorems: RectangleFreeGrid5.exists_rectangleFree_11x36")
    assert journey.parse_ladder(vl) == {'6.1': 'partial', '6.2': 'done', '6.3': 'unknown', '6.4': 'done'}


FIX_LINES = [
    {"slug": "fx", "status": "CANDIDATE", "N": 2, "T": 0.5, "title": "fx", "source_short": "Test source",
     "note": "discovered by scout", "t": "2026-11-27T14:58:09+00:00"},
    {"slug": "fx", "status": "LITCHECK", "note": "lit-check batch 1 dispatched", "t": "2026-11-27T14:58:30+00:00"},
    {"slug": "fx", "note": "Verifier 1: CORRECT (95%). Independent reimplementation.", "t": "2026-11-28T18:05:00+00:00"},
    {"slug": "fx", "status": "PARTIAL", "result_summary": "r(d)=3 for d<=54",
     "verification_level": "6.1 fidelity MATCHES; 6.2 novelty NEW; 6.3: one verifier CORRECT; 6.4 not attempted",
     "t": "2026-11-28T18:44:00+00:00"},
    {"slug": "fx", "status": "PARTIAL", "verification_level": "6.1 fidelity MATCHES; 6.2 novelty NEW; 6.3 CORRECT; 6.4 not attempted",
     "t": "2026-11-28T19:00:00+00:00"},
    {"slug": "other", "status": "CANDIDATE", "note": "discovered by scout", "t": "2026-11-27T14:58:09+00:00"},
]


def make_fixture(tmp_path):
    p = write_ledger(tmp_path, FIX_LINES)
    pd = tmp_path / "problems" / "fx"
    (pd / "attempts").mkdir(parents=True)
    (pd / "attempts" / "01-algebraic.md").write_text("# Attempt\n")
    (pd / "verification.md").write_text("# Verification report\n\n## Statement fidelity: MATCHES\nbody\n")
    (pd / "lean").mkdir()
    (pd / "lean" / "gen.py").write_text("")
    (pd / "lean" / "__pycache__").mkdir()
    (pd / "verification_B.md").write_text("# Report\n- 6.1 fidelity (`reviews/fid.md`): MATCHES Q13\n")
    (pd / "compute" / "sat").mkdir(parents=True)
    (pd / "verification_compute").mkdir()
    (pd / "writeup.tex").write_text("\\documentclass{article}")
    return p, str(tmp_path / "problems")


def load_fixture_recs(p):
    old = ledger.LEDGER; ledger.LEDGER = p
    try:
        return ledger.load()
    finally:
        ledger.LEDGER = old


def test_build_journey_events_and_artifacts(tmp_path):
    p, problems = make_fixture(tmp_path)
    lines = ledger.load_events(p)
    recs = load_fixture_recs(p)
    j = journey.build_journey("fx", lines, recs["fx"], str(tmp_path / "problems" / "fx"))
    assert j.status == "PARTIAL" and j.N == 2 and j.source == "Test source"
    assert [e.kind for e in j.events] == ["scout", "litcheck", "verify", "promote"]
    assert [e.status for e in j.events] == ["CANDIDATE", "LITCHECK", None, "PARTIAL"]
    assert j.events[0].text == "Test source"          # scout row shows the source
    assert j.events[3].text == "PARTIAL"              # status-only line
    a = j.artifacts
    assert a.attempts == ["01-algebraic"]
    assert a.verifications == [("verification.md", "Statement fidelity: MATCHES"),
                               ("verification_B.md", "6.1 fidelity (`reviews/fid.md`): MATCHES Q13")]
    assert a.lean == "wip" and a.lean_detail == "gen.py"
    assert a.writeup == "tex"
    assert sorted(a.compute_dirs) == ["sat", "verification_compute"]
    assert a.ladder == {"6.1": "done", "6.2": "done", "6.3": "done", "6.4": "none"}


def test_build_journey_without_problem_dir(tmp_path):
    p, problems = make_fixture(tmp_path)
    lines = ledger.load_events(p)
    j = journey.build_journey("other", lines, {"slug": "other", "status": "CANDIDATE"}, str(tmp_path / "problems" / "other"))
    assert j.artifacts is None and len(j.events) == 1


def test_build_all_sorted_by_order(tmp_path):
    p, problems = make_fixture(tmp_path)
    lines = ledger.load_events(p)
    recs = load_fixture_recs(p)
    js = journey.build_all(lines, recs, problems)
    assert [j.slug for j in js] == ["fx", "other"]   # PARTIAL sorts before CANDIDATE


def _fixture_journey(tmp_path):
    p, problems = make_fixture(tmp_path)
    lines = ledger.load_events(p)
    recs = load_fixture_recs(p)
    return journey.build_journey("fx", lines, recs["fx"], str(tmp_path / "problems" / "fx"))


def test_render_journey_plain(tmp_path):
    j = _fixture_journey(tmp_path)
    out = journey.render_journey(j, width=80, color=False)
    assert "\x1b" not in out
    lines = out.splitlines()
    assert lines[0].startswith("fx")
    assert "PARTIAL" in lines[1] and "N=2" in lines[1] and "prio=1.0" in lines[1]
    assert out.count("11-27") == 1 and out.count("11-28") == 1   # date once per day
    rows = [l for l in lines if re.match(r"^(11-\d\d|\s{5}) \d\d:\d\d", l)]
    assert len(rows) == 4
    assert rows[2][13] == "✓" and "│" in rows[2]                   # verifier row is a leaf on the rail
    assert "PARTIAL" in rows[3] and rows[3][13] == "●"
    assert "ON DISK" in out and "attempts" in out and "01-algebraic" in out
    assert "LADDER  6.1 ●  6.2 ●  6.3 ●  6.4 ○" in out
    assert all(len(l) <= 80 for l in lines)


def test_render_journey_truncates_unless_full(tmp_path):
    j = _fixture_journey(tmp_path)
    j.events[2].text = "Verifier 1: " + "x" * 200
    short = journey.render_journey(j, width=60, color=False)
    assert any(l.endswith("…") for l in short.splitlines())
    assert all(len(l) <= 60 for l in short.splitlines())
    assert "x" * 200 in journey.render_journey(j, width=60, color=False, full=True)


def test_render_journey_color_and_missing_dir(tmp_path):
    j = _fixture_journey(tmp_path)
    assert "\x1b[" in journey.render_journey(j, color=True)
    j.artifacts = None
    assert "(no problems/fx/ directory)" in journey.render_journey(j, color=False)


def _fixture_all(tmp_path):
    p, problems = make_fixture(tmp_path)
    lines = ledger.load_events(p)
    recs = load_fixture_recs(p)
    return journey.build_all(lines, recs, problems)


def test_render_overview_hides_single_event_problems(tmp_path):
    js = _fixture_all(tmp_path)
    out = journey.render_overview(js, width=80, color=False)
    assert "fx" in out and "other" not in out.split("hidden")[0]
    assert "1 single-event" in out
    row = [l for l in out.splitlines() if " fx" in l][0]
    assert row[0] == "●" and "PARTIAL" in row
    assert "○○✓●" in row and row.rstrip().endswith("4 ev")
    assert all(len(l) <= 80 for l in out.splitlines())


def test_render_overview_all(tmp_path):
    js = _fixture_all(tmp_path)
    out = journey.render_overview(js, width=80, color=False, show_all=True)
    assert "other" in out and "hidden" not in out


def test_resolve_slug():
    slugs = ["kourovka-20-37-hooshmand", "kourovka-21-27-derangement", "behague-hypercube", "hahn-rainbow"]
    assert journey.resolve_slug("behague-hypercube", slugs) == ("behague-hypercube", [])
    assert journey.resolve_slug("beh", slugs) == ("behague-hypercube", [])
    assert journey.resolve_slug("rainbow", slugs) == ("hahn-rainbow", [])          # substring fallback
    assert journey.resolve_slug("kourovka", slugs) == (None, ["kourovka-20-37-hooshmand", "kourovka-21-27-derangement"])
    assert journey.resolve_slug("nope", slugs) == (None, [])


def _run(*args):
    return subprocess.run([sys.executable, str(ROOT / "scripts" / "ledger.py"), "journey", *args],
                          capture_output=True, text=True, env={**os.environ, "NO_COLOR": "1"})


def test_cli_single_problem_live_ledger():
    r = _run("behague-hyper", "--no-color")
    assert r.returncode == 0, r.stderr
    assert "PARTIAL" in r.stdout and "ON DISK" in r.stdout and "\x1b" not in r.stdout


def test_cli_ambiguous_prefix_lists_candidates():
    r = _run("kourovka")
    assert r.returncode == 1
    assert r.stdout.count("kourovka-") >= 2


def test_cli_unknown_slug():
    r = _run("definitely-not-a-slug")
    assert r.returncode == 1 and "no problem" in (r.stdout + r.stderr).lower()


def test_cli_overview_live_ledger():
    r = _run()
    assert r.returncode == 0, r.stderr
    assert "kamatchi-arumugam-distance-antimagic" in r.stdout
    assert "hidden" in r.stdout
    assert "--all" in r.stdout
