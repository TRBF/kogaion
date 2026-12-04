"""Tests for scripts/lint_ledger.py: the honesty rules, mechanised.

Each tmp lab below is built so that it satisfies EVERY lint rule at once (scoring fields §4, novelty
class §6.2, formal_route §3b, claim packet + role reports §6.0/6.3, required fields per status, verdict-
bearing reports §6.5, stall exit §9a); each negative test then breaks exactly one rule. Rules that were
introduced on 2026-12-04/05 are date-gated, so records dated before that are expected to WARN, not fail.
"""
import hashlib, json, pathlib, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
LINT = ROOT / "scripts" / "lint_ledger.py"
sys.path.insert(0, str(ROOT / "scripts"))

NEW = "2026-12-06T00:00:00+00:00"   # after every policy date
OLD = "2026-12-01T00:00:00+00:00"   # grandfathered

# ---------------------------------------------------------------- helpers

def lint(root):
    return subprocess.run([sys.executable, str(LINT), str(root)], capture_output=True, text=True)


def out(r):
    return r.stdout + r.stderr


def lab(tmp_path, *lines):
    """A repo root with one problem dir `toy` (statement.md only) and the given ledger lines."""
    (tmp_path / "ORCHESTRATOR.md").write_text("x")
    pd = tmp_path / "problems" / "toy"
    pd.mkdir(parents=True)
    (pd / "statement.md").write_text("## Exact statement\ns\n")
    write_ledger(tmp_path, *lines)
    return pd


def write_ledger(root, *lines):
    (root / "ledger.jsonl").write_text("".join(json.dumps(l) + "\n" for l in lines))


def report(pd, name, role, sha, verdict="CORRECT", extra_header="", body=""):
    """A role report in the §6.3 template: YAML header, Most-suspicious section, no confidence line."""
    code = ""
    if role == "RECOMPUTE":
        (pd / "verification_compute" / "r").mkdir(parents=True, exist_ok=True)
        (pd / "verification_compute" / "r" / "chk.py").write_text("print(1)\n")
        code = "independent_code: [verification_compute/r/chk.py]\n"
    fetched = "## Fetched\n- Talbot 2003, Thm 3: quoted statement\n" if role == "STEPS" else ""
    (pd / name).write_text(
        f"---\nrole: {role}\nclaim_sha256: {sha}\nverdict: {verdict}\nscope: FULL\n"
        f"{'lean_statement: FAITHFUL' + chr(10) if role == 'FIDELITY' else ''}"
        f"issues_critical: 0\nissues_gap: 0\n{code}{extra_header}---\n# Verification report\n"
        f"## Inputs\nclaim.md\n## Checklist\nF1 PASS: read the source\n{fetched}{body}"
        f"## Most suspicious step that survived\nthe range bound\n"
    )


def result_lab(tmp_path, status="PARTIAL", claim_type="COMPUTATION", t=NEW, lean="pending", **over):
    """A result record dated `t` that passes every rule: claim packet, role reports, fields, writeup.
    Returns (pd, record, claim_sha256)."""
    pd = lab(tmp_path)
    (pd / "writeup.tex").write_text("\\documentclass{article}")
    (pd / "claim.md").write_text("## Claim\nholds for n <= 12\n## Argument\nenumeration\n## Statement\ns\n"
                                 "## Source\nSource: x\n## Certificates\n\n## Known range\n(none recorded)\n")
    sha = hashlib.sha256((pd / "claim.md").read_bytes()).hexdigest()
    verifiers = ["verification_FIDELITY_1.md"]
    report(pd, "verification_FIDELITY_1.md", "FIDELITY", sha)
    if claim_type == "COMPUTATION":
        report(pd, "verification_RECOMPUTE_1.md", "RECOMPUTE", sha); verifiers.append("verification_RECOMPUTE_1.md")
    else:
        for i in (1, 2):
            report(pd, f"verification_STEPS_{i}.md", "STEPS", sha); verifiers.append(f"verification_STEPS_{i}.md")
    if lean == "yes":
        (pd / "lean").mkdir()
    rec = {"slug": "toy", "status": status, "t": t, "note": "x",
           "result_summary": "holds for n <= 12", "verification_level": "6.1 fidelity: CORRECT; 6.3: RECOMPUTE CORRECT",
           "novelty": "new", "novelty_class": "new", "lean": lean, "formal_route": "NONE (tier not installed)",
           "claim_sha256": sha, "claim_type": claim_type, "verifiers": verifiers}
    rec.update(over)
    write_ledger(tmp_path, rec)
    return pd, rec, sha


# ---------------------------------------------------------------- the real ledger

def test_real_ledger_is_clean():
    r = subprocess.run([sys.executable, str(LINT)], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout


# ---------------------------------------------------------------- status never above evidence

def test_status_above_evidence_is_rejected(tmp_path):
    lab(tmp_path, {"slug": "toy", "status": "SOLVED_FORMAL", "t": "2026-01-01"})
    r = lint(tmp_path)
    assert r.returncode == 1
    assert "verification" in r.stdout and "writeup.tex" in r.stdout and "result_summary" in r.stdout
    assert "novelty" in out(r)  # §6.2 novelty class is required on every result


def test_fully_evidenced_result_passes(tmp_path):
    result_lab(tmp_path)
    r = lint(tmp_path)
    assert r.returncode == 0, out(r)


# ---------------------------------------------------------------- §4 scoring fields (C-01)

OPEN_OK = {"slug": "toy", "status": "OPEN", "t": OLD, "N": 3, "T": 0.3, "lit_verdict": "OPEN (high)",
           "next_step": "computer on statement.md -> compute/report.md", "note": "x"}


def test_open_without_target_is_rejected(tmp_path):
    lab(tmp_path, OPEN_OK)
    r = lint(tmp_path)
    assert r.returncode == 1
    assert "without scoring fields ['target']" in r.stdout


def test_open_with_target_passes(tmp_path):
    lab(tmp_path, {**OPEN_OK, "target": "n=12 case (16796 triangulations)"})
    r = lint(tmp_path)
    assert r.returncode == 0, out(r)


# ---------------------------------------------------------------- §6.2 novelty (C-02)

def test_independent_reproof_needs_prefix(tmp_path):
    result_lab(tmp_path, novelty="independent_reproof", novelty_class="independent_reproof",
               novelty_prior="https://example.org/x, 2026-11-27", result_summary="x")
    r = lint(tmp_path)
    assert r.returncode == 1
    assert "Independent reproof" in r.stdout


def test_independent_reproof_with_prefix_passes(tmp_path):
    result_lab(tmp_path, novelty="independent_reproof", novelty_class="independent_reproof",
               novelty_prior="https://example.org/x, 2026-11-27",
               result_summary="Independent reproof of a result first posted at https://example.org/x on 2026-11-27: x")
    r = lint(tmp_path)
    assert r.returncode == 0, out(r)


# ---------------------------------------------------------------- §3b formal_route (C-03)

IN_PROGRESS_OK = {"slug": "toy", "status": "IN_PROGRESS", "t": NEW, "N": 3, "T": 0.3, "target": "n <= 12",
                  "lit_verdict": "OPEN (high)", "round": 1, "note": "x",
                  "next_step": "solver on statement.md -> attempts/01.md"}


def test_in_progress_after_policy_needs_formal_route(tmp_path):
    lab(tmp_path, IN_PROGRESS_OK)
    r = lint(tmp_path)
    assert r.returncode == 1
    assert "formal_route" in r.stdout


def test_formal_route_tier_not_installed_passes(tmp_path):
    lab(tmp_path, {**IN_PROGRESS_OK, "formal_route": "NONE (tier not installed)"})
    r = lint(tmp_path)
    assert r.returncode == 0, out(r)


# ---------------------------------------------------------------- §6.0/6.3 claim packet and role reports (C-04)

def test_result_after_policy_needs_verifiers(tmp_path):
    pd, rec, sha = result_lab(tmp_path)
    del rec["verifiers"]
    write_ledger(tmp_path, rec)
    r = lint(tmp_path)
    assert r.returncode == 1
    assert "verifiers" in r.stdout


def test_recompute_code_must_live_under_problem_dir(tmp_path):
    pd, rec, sha = result_lab(tmp_path)
    report(pd, "verification_RECOMPUTE_1.md", "RECOMPUTE", sha)
    txt = (pd / "verification_RECOMPUTE_1.md").read_text().replace("verification_compute/r/chk.py", "/tmp/x.py")
    (pd / "verification_RECOMPUTE_1.md").write_text(txt)
    r = lint(tmp_path)
    assert r.returncode == 1
    assert "not under problems" in r.stdout


def test_missing_verifier_report_is_an_error_not_a_traceback(tmp_path):
    pd, rec, sha = result_lab(tmp_path)
    rec["verifiers"].append("verification_STEPS_9.md")
    write_ledger(tmp_path, rec)
    r = lint(tmp_path)
    assert r.returncode == 1
    assert "missing" in r.stdout and "Traceback" not in out(r)


def test_confidence_percentage_is_rejected_but_scope_percentages_are_not(tmp_path):
    pd, rec, sha = result_lab(tmp_path)
    report(pd, "verification_RECOMPUTE_1.md", "RECOMPUTE", sha, body="I confirmed 4.7% of the class by hand.\n")
    assert lint(tmp_path).returncode == 0
    report(pd, "verification_RECOMPUTE_1.md", "RECOMPUTE", sha, body="## Confidence: high (~90%)\n")
    r = lint(tmp_path)
    assert r.returncode == 1
    assert "confidence" in r.stdout.lower()


def test_editing_claim_after_reports_voids_them(tmp_path):
    pd, rec, sha = result_lab(tmp_path)
    (pd / "claim.md").write_text((pd / "claim.md").read_text() + "\nnow for n <= 13\n")
    r = lint(tmp_path)
    assert r.returncode == 1
    assert "void report" in r.stdout or "claim_sha256" in r.stdout


def test_theorem_needs_two_steps_reports(tmp_path):
    pd, rec, sha = result_lab(tmp_path, claim_type="THEOREM")
    assert lint(tmp_path).returncode == 0
    rec["verifiers"].remove("verification_STEPS_2.md")
    write_ledger(tmp_path, rec)
    r = lint(tmp_path)
    assert r.returncode == 1
    assert "STEPS" in r.stdout


def test_old_result_reasserted_after_policy_is_not_gated(tmp_path):
    pd = lab(tmp_path,
             {"slug": "toy", "status": "PARTIAL", "t": "2026-11-20T00:00:00+00:00", "note": "x",
              "result_summary": "s", "verification_level": "v", "novelty": "new", "novelty_class": "new", "lean": "pending"},
             {"slug": "toy", "status": "PARTIAL", "t": "2026-12-10T00:00:00+00:00", "note": "re-asserted"})
    (pd / "writeup.tex").write_text("\\documentclass{article}")
    (pd / "verification.md").write_text("## Verdict: CORRECT\n")
    r = lint(tmp_path)
    assert r.returncode == 0, out(r)


# ---------------------------------------------------------------- required fields per status (C-12)

def test_solved_formal_without_lean_yes_is_rejected(tmp_path):
    result_lab(tmp_path, status="SOLVED_FORMAL", lean="partial", verification_level="DRAT certificate")
    r = lint(tmp_path)
    assert r.returncode == 1
    assert "lean: yes" in r.stdout


def test_solved_formal_with_submission_lean_dir_passes(tmp_path):
    pd, rec, sha = result_lab(tmp_path, status="SOLVED_FORMAL", lean="yes", verification_level="DRAT certificate")
    (pd / "lean").rmdir()
    (pd / "submissions" / "abc123" / "lean").mkdir(parents=True)
    r = lint(tmp_path)
    assert r.returncode == 0, out(r)


def test_pre_policy_result_missing_novelty_only_warns(tmp_path):
    pd = lab(tmp_path, {"slug": "toy", "status": "PARTIAL", "t": OLD, "note": "x", "result_summary": "s",
                        "verification_level": "v", "novelty_class": "unassessed-before-2026-12-05"})
    (pd / "writeup.tex").write_text("\\documentclass{article}")
    (pd / "verification.md").write_text("## Verdict: CORRECT\n")
    r = lint(tmp_path)
    assert r.returncode == 0, out(r)
    assert "WARN" in out(r)


def test_archive_lines_are_exempt_from_per_status_fields(tmp_path):
    lab(tmp_path, {"slug": "toy", "status": "UNVERIFIED", "t": NEW, "title": "toy", "lean": "none",
                   "result_summary": "accepted via the shared ledger: informal",
                   "verification_level": "shared ledger: informal submission, not kernel-checked; fidelity ok; novelty new",
                   "novelty": "new", "submitted_by": "lab-abcdef", "submission_id": "x"})
    r = lint(tmp_path)
    assert r.returncode == 0, out(r)


def test_archive_result_line_needs_the_submission_gate_record(tmp_path):
    sid = "0123abcd-0000-4000-8000-000000000000"
    pd = lab(tmp_path, {"slug": "toy", "status": "SOLVED_FORMAL", "t": NEW, "title": "toy", "lean": "yes",
                        "result_summary": "accepted via the shared ledger", "verification_level": "shared ledger: kernel-checked",
                        "novelty": "new", "submitted_by": "lab-abcdef", "submission_id": sid})
    (pd / "writeup.tex").write_text("\\documentclass{article}")
    (pd / "verification-shared.md").write_text("# Verification via the shared ledger\n\npointer only\n")
    r = lint(tmp_path)
    assert r.returncode == 1 and "submissions/<id6>/" in r.stdout, out(r)
    gate = pd / "submissions" / "0123ab" / "verification-shared.md"
    gate.parent.mkdir(parents=True)
    (gate.parent / "lean").mkdir()
    gate.write_text("| gate | verdict |\n|---|---|\n| 1 build | `pass` |\n")
    r = lint(tmp_path)
    assert r.returncode == 0, out(r)


# ---------------------------------------------------------------- §6.5 a report without a verdict is no report (C-13)

def test_empty_verification_report_is_not_evidence(tmp_path):
    pd = lab(tmp_path, {"slug": "toy", "status": "PARTIAL", "t": OLD, "note": "x", "result_summary": "s",
                        "verification_level": "v", "novelty": "new", "novelty_class": "new", "lean": "pending"})
    (pd / "writeup.tex").write_text("\\documentclass{article}")
    (pd / "verification.md").write_text("")
    r = lint(tmp_path)
    assert r.returncode == 1
    assert "containing a verdict" in r.stdout
    (pd / "verification.md").write_text("## Verdict: CORRECT\n")
    r = lint(tmp_path)
    assert r.returncode == 0, out(r)


def test_status_lists_unfinished(tmp_path, monkeypatch):
    import ledger
    monkeypatch.setattr(ledger, "ROOT", str(tmp_path))
    monkeypatch.setattr(ledger, "LEDGER", str(tmp_path / "ledger.jsonl"))
    monkeypatch.setattr(ledger, "STATUS", str(tmp_path / "STATUS.md"))
    for slug in ("dead", "done", "running"):
        (tmp_path / "problems" / slug).mkdir(parents=True)
    (tmp_path / "problems" / "done" / "verification_2.md").write_text("## Verdict: GAP\n")
    write_ledger(tmp_path,
                 {"slug": "dead", "status": "UNVERIFIED", "t": OLD, "note": "x"},
                 {"slug": "done", "status": "UNVERIFIED", "t": OLD, "note": "x"},
                 {"slug": "running", "status": "IN_PROGRESS", "t": OLD, "note": "x"})
    ledger.status()
    s = (tmp_path / "STATUS.md").read_text()
    assert "## Unfinished work" in s
    dead, done = [l for l in s.splitlines() if l.startswith("| dead ")][0], [l for l in s.splitlines() if l.startswith("| done ")][0]
    assert "no verdict on disk" in dead and "verification_2.md" in done and "verdict on disk" in done
    assert "| running " in s
    write_ledger(tmp_path, {"slug": "quiet", "status": "OPEN", "t": OLD, "note": "x"})
    ledger.status()
    assert "## Unfinished work" not in (tmp_path / "STATUS.md").read_text()


# ---------------------------------------------------------------- §9a stall exit (C-15)

def test_stalled_without_lemmas_is_rejected(tmp_path):
    lab(tmp_path, {"slug": "toy", "status": "STALLED", "t": "2026-12-10"})
    r = lint(tmp_path)
    assert r.returncode == 1
    assert "lemmas.md" in r.stdout and "stall_reason" in r.stdout


def test_old_stalled_is_grandfathered(tmp_path):
    lab(tmp_path, {"slug": "toy", "status": "STALLED", "t": "2026-11-27"})
    r = lint(tmp_path)
    assert r.returncode == 0, out(r)
