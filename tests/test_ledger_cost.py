"""Per-dispatch cost fields on ledger upserts, `ledger.py cost`, and the tokens column in STATUS.md
(ORCHESTRATOR §7.1; issue #16)."""
import json, sys
from pathlib import Path
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from tests.test_ledger_upsert import ledger, _lines  # noqa: E402,F401  (fixture reuse)

OPEN = {"slug": "toy", "status": "OPEN", "N": 3, "T": 0.2, "lit_verdict": "OPEN (high)", "note": "x",
        "next_step": "computer on statement.md -> compute/report.md"}


def _refused(mod, capsys, obj):
    with pytest.raises(SystemExit) as e:
        mod.upsert_many([obj])
    assert e.value.code == 2
    return capsys.readouterr().err


def test_cost_fields_ride_on_a_report_upsert(ledger, tmp_path):
    ledger.upsert_many([{**OPEN, "agent": "lit-checker", "model_used": "opus", "tokens_in": 120000, "tokens_out": 8000}])
    line = _lines(tmp_path)[-1]
    assert (line["agent"], line["model_used"], line["tokens_in"], line["tokens_out"]) == ("lit-checker", "opus", 120000, 8000)


def test_cost_only_upsert_needs_no_note(ledger, tmp_path):
    """A dispatch that returned nothing still records what it spent (status-less bookkeeping, §7.1 rule 6)."""
    ledger.upsert_many([OPEN])
    ledger.upsert_many([{"slug": "toy", "agent": "computer", "model_used": "sonnet", "tokens_total": 5000}])
    assert _lines(tmp_path)[-1]["tokens_total"] == 5000


@pytest.mark.parametrize("bad, msg", [
    ({"agent": "computer", "model_used": "sonnet", "tokens_in": -1}, "tokens_in must be a non-negative integer"),
    ({"agent": "computer", "model_used": "sonnet", "tokens_out": "12k"}, "tokens_out must be a non-negative integer"),
    ({"agent": "computer", "model_used": "gpt", "tokens_total": 1}, "model_used must name"),
    ({"agent": "wizard", "model_used": "opus", "tokens_total": 1}, "agent in"),
    ({"tokens_total": 10}, "token fields travel with agent and model_used"),
    ({"agent": "computer", "model_used": "sonnet", "escalated_from": "sonnet"}, "escalated_from is set only on the Opus"),
])
def test_invalid_cost_fields_are_refused(ledger, tmp_path, capsys, bad, msg):
    ledger.upsert_many([OPEN])
    n = len(_lines(tmp_path))
    err = _refused(ledger, capsys, {"slug": "toy", **bad})
    assert msg in err
    assert len(_lines(tmp_path)) == n


def test_full_model_ids_name_their_tier(ledger):
    assert ledger.model_tier("claude-sonnet-5-5") == "sonnet"
    assert ledger.model_tier("claude-opus-5-5") == "opus"
    assert ledger.model_tier("HAIKU") == "haiku"
    assert ledger.model_tier("gpt-5") is None


def test_cost_sums_every_line_by_agent_and_model(ledger, tmp_path):
    ledger.upsert_many([{**OPEN, "agent": "lit-checker", "model_used": "opus", "tokens_in": 100, "tokens_out": 10}])
    ledger.upsert_many([{"slug": "toy", "agent": "computer", "model_used": "sonnet", "tokens_total": 40}])
    ledger.upsert_many([{"slug": "toy", "note": "re-dispatch", "agent": "computer", "model_used": "claude-opus-5-5",
                         "escalated_from": "sonnet", "tokens_in": 70, "tokens_out": 5}])
    ledger.upsert_many([{"slug": "other", "note": "scouted", "agent": "scout", "model_used": "sonnet", "tokens_total": 9}])
    assert ledger.cost_by_slug() == {"toy": 225, "other": 9}
    rows = {(r[0], r[1]): r for r in ledger.cost_rows("toy")}
    assert rows[("lit-checker", "opus")][2:] == (1, 100, 10, 110, 0)
    assert rows[("computer", "opus")][2:] == (1, 70, 5, 75, 1)
    assert rows[("computer", "sonnet")][2:] == (1, 0, 0, 40, 0)
    rep = ledger.cost_report("toy")
    assert "total 225 tokens" in rep and "escalations 1" in rep and "other" not in rep


def test_cost_report_without_data(ledger):
    assert "no dispatch" in ledger.cost_report()


def test_status_shows_tokens_per_active_problem(ledger, tmp_path):
    ledger.upsert_many([{**OPEN, "agent": "lit-checker", "model_used": "opus", "tokens_total": 1234}])
    ledger.status()
    txt = (tmp_path / "STATUS.md").read_text()
    head = next(l for l in txt.splitlines() if l.startswith("| slug | status | N | T | L"))
    row = next(l for l in txt.splitlines() if l.startswith("| toy |"))
    cols = [c.strip() for c in head.strip("|").split("|")]
    assert cols[cols.index("tokens")] == "tokens"
    assert [c.strip() for c in row.strip("|").split("|")][cols.index("tokens")] == "1234"
