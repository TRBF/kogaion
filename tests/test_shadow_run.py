"""scripts/shadow_run.py: problem selection, decision parsing and the 95% / no-promotion gate (ORCHESTRATOR §7.1)."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import shadow_run as sr  # noqa: E402


def _rec(slug, status, statement="Is every graph G with property P 3-colourable?"):
    return {"slug": slug, "status": status, "scout_record": {"statement": statement, "source": f"Paper {slug}, https://x/{slug}"}}


RECS = {r["slug"]: r for r in [
    _rec("a-solved", "ALREADY_SOLVED"), _rec("b-parked", "PARKED"), _rec("c-open", "OPEN"), _rec("d-partial", "PARTIAL"),
    _rec("e-open", "OPEN"), _rec("f-cand", "CANDIDATE"), {"slug": "_operator", "status": "POLICY"},
    {"slug": "g-noscout", "status": "OPEN"},
]}


def test_select_mixes_statuses_and_skips_undecided():
    got = [r["slug"] for r in sr.select(RECS, 4)]
    assert got == ["a-solved", "c-open", "b-parked", "d-partial"]  # one per status, statuses in name order
    assert "f-cand" not in [r["slug"] for r in sr.select(RECS, 50)]
    assert "g-noscout" not in [r["slug"] for r in sr.select(RECS, 50)]
    assert [r["slug"] for r in sr.select(RECS, 50, ["e-open"])] == ["e-open"]


def test_triage_decision():
    assert sr.triage_decision("TRIAGE x\nrecommend: FULL-CHECK — looks open") == "positive"
    assert sr.triage_decision("**recommend:** PARK — unclear") == "negative"
    assert sr.triage_decision("recommend: SKIP — solved 2019") == "negative"
    assert sr.triage_decision("I could not finish.") is None


def test_scout_statement_from_fenced_json():
    text = 'Here it is\n```json\n[{"slug": "x", "statement": "Is  every graph\\nG with property P 3-colourable?"}]\n```'
    st = sr.scout_statement(text)
    assert sr.statement_ratio(st, RECS["c-open"]["scout_record"]["statement"]) == 1.0
    assert sr.scout_statement("no json here") is None


def _fake(replies):
    def run(prompt, model):
        slug = next(s for s in replies if f"Slug: {s}" in prompt)
        r = replies[slug]
        if isinstance(r, Exception): raise r
        return r, 1000, 100
    return run


def test_gate_passes_on_full_agreement(capsys):
    replies = {"a-solved": "recommend: SKIP — solved", "b-parked": "recommend: PARK — x",
               "c-open": "recommend: FULL-CHECK — y", "d-partial": "recommend: FULL-CHECK — z"}
    assert sr.main(["--role", "triage", "--model", "sonnet", "--n", "4"], run=_fake(replies), recs=RECS) == 0
    out = capsys.readouterr().out
    assert "Agreement 4/4 = 100%" in out and "Gate: PASS" in out and "sonnet tokens: 4000 in, 400 out" in out


def test_a_single_promotion_fails_the_gate(capsys):
    replies = {"a-solved": "recommend: FULL-CHECK — looks open", "b-parked": "recommend: PARK",
               "c-open": "recommend: FULL-CHECK", "d-partial": "recommend: FULL-CHECK"}
    assert sr.main(["--role", "triage", "--model", "haiku", "--n", "4"], run=_fake(replies), recs=RECS) == 1
    out = capsys.readouterr().out
    assert "promotions (negative -> positive) 1" in out and "- a-solved [ALREADY_SOLVED]" in out


def test_dead_run_is_incomplete_not_agreement(capsys):
    replies = {"a-solved": RuntimeError("timeout"), "b-parked": "recommend: PARK",
               "c-open": "recommend: FULL-CHECK", "d-partial": "recommend: FULL-CHECK"}
    assert sr.main(["--role", "triage", "--model", "sonnet", "--n", "4"], run=_fake(replies), recs=RECS) == 1
    assert "incomplete runs 1" in capsys.readouterr().out


def test_scout_role_compares_statements(capsys):
    good = '```json\n{"statement": "Is every graph G with property P 3-colourable?"}\n```'
    bad = '```json\n{"statement": "Is every planar graph 4-colourable?"}\n```'
    replies = {"a-solved": good, "b-parked": good, "c-open": good, "d-partial": bad}
    assert sr.main(["--role", "scout", "--model", "haiku", "--n", "4"], run=_fake(replies), recs=RECS) == 1
    assert "Agreement 3/4 = 75%" in capsys.readouterr().out


def test_alongside_compares_with_a_fresh_opus_run(capsys):
    calls = []
    def run(prompt, model):
        calls.append(model)
        return ("recommend: PARK" if model == "opus" else "recommend: PARK"), 10, 1
    assert sr.main(["--role", "triage", "--model", "sonnet", "--slugs", "c-open", "--alongside"], run=run, recs=RECS) == 0
    assert calls == ["sonnet", "opus"]
    assert "compared with a fresh Opus run" in capsys.readouterr().out


def test_dry_run_calls_no_model(capsys):
    def run(*a): raise AssertionError("model called")
    assert sr.main(["--role", "triage", "--model", "sonnet", "--n", "2", "--dry-run"], run=run, recs=RECS) == 0
