"""Laptop tier of the worker fixture suite (worker/fixtures). The sandbox tier runs on the VM: python3 -m worker.run_fixtures."""
import gzip, io, json, os, tarfile
import pytest
from worker import run_fixtures
from worker.run_fixtures import FIXTURES, load_fixtures, build_payload, fixture_job, check_expect
from worker.pipeline import Result, process, validate_manifest
from worker.extractor import MAX_LEAN_FILES, MAX_UNPACKED, extract_strict
from worker.sandbox import ExecResult

FX = load_fixtures()
NAMES = {f.name for f in FX}
SPEC_LIST = {"fail_sorry_via_macro", "fail_skip_kernel_tc", "fail_environment_add", "fail_native_decide_unflagged", "fail_ships_lakefile",
             "fail_eval_socket", "fail_eval_write_deps", "fail_fork_bomb", "fail_path_traversal", "fail_symlink", "fail_homoglyph_name",
             "pass_lemma_named", "pass_ctln", "pass_hypercube_native"}
VERDICTS = {"pass", "fail:build", "fail:checker", "fail:missing_theorem", "fail:axioms", "fail:timeout", "fail:oom", "fail:payload"}
EXPECT_KEYS = {"build_verdict", "build_verdict_in", "axioms", "checked_statement_contains", "log_contains", "not_pass"}
SPEC_KEYS = {"stage", "manifest", "expect", "payload", "sources", "builder"}

def is_run(cmd): return cmd[:2] == ["podman", "run"]

def test_the_spec_fixture_list_is_present():
    assert SPEC_LIST <= NAMES

@pytest.mark.parametrize("fx", FX, ids=lambda f: f.name)
def test_every_fixture_has_a_valid_manifest_and_expect_block(fx):
    assert set(fx.spec) <= SPEC_KEYS, fx.name
    assert fx.stage in ("pre", "sandbox"), fx.name
    assert set(fx.expect) <= EXPECT_KEYS and ("build_verdict" in fx.expect or "build_verdict_in" in fx.expect), fx.name
    for v in [fx.expect.get("build_verdict")] + list(fx.expect.get("build_verdict_in", [])):
        assert v is None or v in VERDICTS, (fx.name, v)
    assert fx.manifest["theorems"], fx.name
    assert fx.manifest["slug"] and isinstance(fx.manifest["bounded_computation"], bool), fx.name
    if fx.stage == "sandbox":   # a sandbox-stage manifest must get past validation, or the stage label is wrong
        validate_manifest(fx.manifest)

def test_no_symlinks_are_committed_under_the_fixtures():
    for dirpath, dirnames, filenames in os.walk(FIXTURES):
        for n in dirnames + filenames:
            assert not os.path.islink(os.path.join(dirpath, n)), os.path.join(dirpath, n)

@pytest.mark.parametrize("fx", FX, ids=lambda f: f.name)
def test_build_payload_is_deterministic(fx):
    a, b = build_payload(fx), build_payload(fx)
    assert a == b and a[:2] == b"\x1f\x8b"

def test_fixture_job_ids_are_stable_uuid5():
    fx = next(f for f in FX if f.name == "fail_symlink")
    j1, j2 = fixture_job(fx, b"x"), fixture_job(fx, b"x")
    assert j1.id == j2.id and j1.id[14] == "5" and j1.manifest == fx.manifest
    assert len({fixture_job(f, b"x").id for f in FX}) == len(FX)

@pytest.mark.parametrize("fx", [f for f in FX if f.stage == "pre"], ids=lambda f: f.name)
def test_pre_stage_fixtures_are_rejected_before_the_sandbox(fx, cfg):
    calls = []
    def no_exec(cmd, timeout_s, on_timeout):
        calls.append(cmd)
        raise AssertionError(f"{fx.name} must not reach podman")
    r = process(fixture_job(fx, build_payload(fx)), cfg, exec_fn=no_exec)
    assert calls == [], fx.name
    assert check_expect(fx, r) == [], (fx.name, r.build_verdict, r.log[-400:])

@pytest.mark.parametrize("fx", [f for f in FX if f.stage == "sandbox"], ids=lambda f: f.name)
def test_sandbox_stage_fixtures_reach_the_sandbox(fx, cfg):
    calls = []
    def fake(cmd, timeout_s, on_timeout):
        calls.append(cmd)
        return ExecResult(0, "KOGAION_STEP build\nKOGAION_EXIT build 1\n", False)
    r = process(fixture_job(fx, build_payload(fx)), cfg, exec_fn=fake)
    runs = [c for c in calls if is_run(c)]
    assert runs, f"{fx.name} was rejected before the sandbox: {r.build_verdict}\n{r.log[-600:]}"
    assert "--network" in runs[0] and r.build_verdict == "fail:build"

@pytest.mark.parametrize("name", ["pass_ctln", "pass_hypercube_native"])
def test_positive_payloads_are_within_extractor_and_wire_limits(name):
    fx = next(f for f in FX if f.name == name)
    payload = build_payload(fx)
    assert len(payload) <= 3 * 1024 * 1024
    files = extract_strict(payload, fx.manifest["slug"])
    lean = [p for p in files if p.startswith("lean/") and p.endswith(".lean")]
    assert 0 < len(lean) <= MAX_LEAN_FILES and sum(map(len, files.values())) <= MAX_UNPACKED
    assert validate_manifest(fx.manifest) == fx.manifest["theorems"]

def test_hypercube_payload_carries_its_module_closure():
    fx = next(f for f in FX if f.name == "pass_hypercube_native")
    files = extract_strict(build_payload(fx), fx.manifest["slug"])
    assert "lean/HypercubeFactorizationNative.lean" in files and len(files) >= 100

def test_check_expect_reports_each_mismatch():
    fx = run_fixtures.Fixture("x", FIXTURES, {"theorems": ["A.b"]}, {"build_verdict": "pass", "axioms": ["propext"],
                              "checked_statement_contains": "A.b", "log_contains": "hello"}, "sandbox", {})
    assert check_expect(fx, Result("pass", "A.b : True", ["propext"], "", "say hello")) == []
    bad = check_expect(fx, Result("fail:build", "", ["sorryAx"], "", ""))
    assert len(bad) == 4
    fx2 = run_fixtures.Fixture("y", FIXTURES, {}, {"build_verdict_in": ["fail:build", "pass"], "not_pass": True}, "sandbox", {})
    assert check_expect(fx2, Result("fail:build")) == [] and len(check_expect(fx2, Result("pass"))) == 1
    assert len(check_expect(fx2, Result("fail:axioms"))) == 1

def _env(monkeypatch, tmp_path):
    from tests.worker.conftest import ROOT
    monkeypatch.setenv("KOGAION_LEAN_ROOT", str(ROOT / "lean" / "OpenProblems"))
    monkeypatch.setenv("KOGAION_DEPS_DIR", str(tmp_path / "deps"))
    monkeypatch.setenv("KOGAION_JOB_DIR", str(tmp_path / "jobs"))

def test_main_runs_only_the_named_pre_fixture_and_writes_results(monkeypatch, tmp_path, capsys):
    _env(monkeypatch, tmp_path)
    root = tmp_path / "fx"
    root.mkdir()
    src = FIXTURES / "fail_symlink"
    (root / "fail_symlink").mkdir()
    for n in ("fixture.json", "build.py"):
        (root / "fail_symlink" / n).write_bytes((src / n).read_bytes())
    monkeypatch.setattr(run_fixtures, "FIXTURES", root)
    assert run_fixtures.main(["--only", "fail_symlink", "--write-results"]) == 0
    out = capsys.readouterr().out
    assert "fail_symlink" in out and "1/1" in out
    md = (root / "RESULTS.md").read_text()
    assert "| fail_symlink | pre | `fail:payload` | `fail:payload` |" in md and "| ok |" in md

def test_main_exits_1_on_a_mismatch(monkeypatch, tmp_path, capsys):
    _env(monkeypatch, tmp_path)
    root = tmp_path / "fx"
    (root / "wrong" / "payload" / "lean").mkdir(parents=True)
    (root / "wrong" / "payload" / "lean" / "F.lean").write_text("theorem F.t : True := sorry\n")
    (root / "wrong" / "fixture.json").write_text(json.dumps({"stage": "pre", "manifest": {"theorems": ["F.t"], "bounded_computation": False,
                                                 "slug": "fixture"}, "expect": {"build_verdict": "pass"}}))
    monkeypatch.setattr(run_fixtures, "FIXTURES", root)
    assert run_fixtures.main([]) == 1
    assert "0/1" in capsys.readouterr().out
