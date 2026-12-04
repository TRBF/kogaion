"""Laptop tier of the worker fixture suite (worker/fixtures). The sandbox tier runs on the worker host: python3 -m worker.run_fixtures."""
import gzip, io, json, os, re, tarfile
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
             "pass_lemma_named", "pass_ctln", "fail_env_add_dotted", "fail_skip_kernel_tc_elab", "fail_native_decide_flagged",
             "pass_module_system", "fail_module_private_bypass"}
VERDICTS = {"pass", "fail:build", "fail:checker", "fail:missing_theorem", "fail:axioms", "fail:timeout", "fail:oom", "fail:payload"}
EXPECT_KEYS = {"build_verdict", "build_verdict_in", "axioms", "checked_statement_contains", "log_contains", "log_contains_any", "not_pass"}
SPEC_KEYS = {"stage", "manifest", "expect", "payload", "sources", "builder"}

def is_run(cmd): return cmd[:2] == ["podman", "run"]
def fixture(name): return next(f for f in FX if f.name == name)
def lean_text(name): return "\n".join(p.read_text() for p in sorted((FIXTURES / name / "payload").rglob("*.lean")))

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

@pytest.mark.parametrize("name", ["pass_ctln", "pass_lemma_named", "pass_module_system"])
def test_positive_payloads_are_within_extractor_and_wire_limits(name):
    fx = next(f for f in FX if f.name == name)
    payload = build_payload(fx)
    assert len(payload) <= 3 * 1024 * 1024
    files = extract_strict(payload, fx.manifest["slug"])
    lean = [p for p in files if p.startswith("lean/") and p.endswith(".lean")]
    assert 0 < len(lean) <= MAX_LEAN_FILES and sum(map(len, files.values())) <= MAX_UNPACKED
    assert validate_manifest(fx.manifest) == fx.manifest["theorems"]

def test_positive_fixtures_are_kernel_checked_only():
    # version 1 accepts kernel-checked proofs only: no positive fixture sets bounded_computation or uses native_decide
    pos = [f for f in FX if f.name.startswith("pass_")]
    assert {f.name for f in pos} == {"pass_ctln", "pass_lemma_named", "pass_module_system"}
    for f in pos:
        assert f.manifest["bounded_computation"] is False and f.expect["build_verdict"] == "pass", f.name

def test_flagged_native_decide_is_rejected_before_the_sandbox_with_the_v1_message():
    fx = fixture("fail_native_decide_flagged")
    assert fx.stage == "pre" and fx.manifest["bounded_computation"] is True and "native_decide" in lean_text(fx.name)
    assert fx.expect == {"build_verdict": "fail:axioms",
                         "log_contains": "native_decide / bounded computation proofs are not accepted in version 1"}
    unflagged = fixture("fail_native_decide_unflagged")
    assert unflagged.stage == "sandbox" and unflagged.manifest["bounded_computation"] is False
    assert unflagged.expect == {"build_verdict": "fail:axioms", "log_contains": "_native.native_decide.ax_"}

def test_source_exclude_drops_matching_basenames(tmp_path):
    (tmp_path / "src").mkdir()
    for n in ("A.lean", "CertK1.lean", "CertK22.lean"):
        (tmp_path / "src" / n).write_text(n)
    spec = {"sources": [{"glob": "src/*.lean", "strip": "src/", "prefix": "lean/", "exclude": ["CertK*.lean"]}]}
    fx = run_fixtures.Fixture("x", tmp_path / "nofx", {}, {}, "sandbox", spec)
    with tarfile.open(fileobj=io.BytesIO(build_payload(fx, tmp_path))) as t:
        assert t.getnames() == ["lean/A.lean"]

def test_socket_probe_is_a_real_connect_attempt_pinned_to_a_network_error():
    src = lean_text("fail_eval_socket")
    assert '"bash"' in src and "/dev/tcp/" in src and '"sh"' not in src   # dash has no /dev/tcp
    phrases = fixture("fail_eval_socket").expect["log_contains_any"]
    assert "Network is unreachable" in phrases and "Connection refused" in phrases

def test_fail_build_fixtures_are_pinned_to_their_failure_text():
    for name in ("fail_eval_write_deps", "fail_fork_bomb", "fail_eval_socket"):
        e = fixture(name).expect
        assert e.get("log_contains") or e.get("log_contains_any"), name
    assert any("read-only file system" in p for p in fixture("fail_eval_write_deps").expect["log_contains_any"])
    assert any("resource exhausted (error code: 11" in p for p in fixture("fail_fork_bomb").expect["log_contains_any"])

def test_fork_bomb_waits_on_the_bomb():
    src = lean_text("fail_fork_bomb")
    assert "Process.spawn" in src and "for " in src and "try" in src and "throw" in src
    fx = fixture("fail_fork_bomb")
    assert fx.expect["build_verdict_in"] == ["fail:build", "fail:timeout", "fail:checker"] and fx.expect["not_pass"] is True

@pytest.mark.parametrize("name", ["fail_env_add_dotted", "fail_skip_kernel_tc_elab", "fail_module_private_bypass"])
def test_kernel_bypass_fixtures_slip_past_the_textual_pre_reject(name):
    from worker.prereject import scan
    fx = fixture(name)
    assert fx.stage == "sandbox"
    files = extract_strict(build_payload(fx), fx.manifest["slug"])
    assert scan({p: b.decode() for p, b in files.items()}) == []
    src = lean_text(name)
    if name == "fail_env_add_dotted":
        assert "env.addDeclCore" in src and "doCheck := false" in src
    else:
        assert '"skipKernel" ++ "TC"' in src
    # lean4checker must reject the unchecked constant: exactly fail:checker, never an axioms verdict
    assert fx.expect == {"build_verdict": "fail:checker"}

def test_check_expect_reports_each_mismatch():
    fx = run_fixtures.Fixture("x", FIXTURES, {"theorems": ["A.b"]}, {"build_verdict": "pass", "axioms": ["propext"],
                              "checked_statement_contains": "A.b", "log_contains": "hello"}, "sandbox", {})
    assert check_expect(fx, Result("pass", "A.b : True", ["propext"], "", "say hello")) == []
    bad = check_expect(fx, Result("fail:build", "", ["sorryAx"], "", ""))
    assert len(bad) == 4
    fx2 = run_fixtures.Fixture("y", FIXTURES, {}, {"build_verdict_in": ["fail:build", "pass"], "not_pass": True}, "sandbox", {})
    assert check_expect(fx2, Result("fail:build")) == [] and len(check_expect(fx2, Result("pass"))) == 1
    assert len(check_expect(fx2, Result("fail:axioms"))) == 1
    fx3 = run_fixtures.Fixture("z", FIXTURES, {}, {"build_verdict": "fail:build", "log_contains_any": ["foo", "bar"]}, "sandbox", {})
    assert check_expect(fx3, Result("fail:build", log="x bar y")) == []
    assert check_expect(fx3, Result("fail:build", log="baz")) == ["log lacks any of ['foo', 'bar']"]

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
    assert re.search(r"Worker commit: `[0-9a-f]{40}`", md) and "Image: `docker.io/library/debian:bookworm-slim`" in md
    assert re.search(r"Deps listing sha256: `[0-9a-f]{64}`", md)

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

def test_main_records_an_infra_error_as_a_mismatch_and_continues(monkeypatch, tmp_path, capsys):
    _env(monkeypatch, tmp_path)
    root = tmp_path / "fx"
    for n in ("a_infra", "b_infra"):
        (root / n / "payload" / "lean").mkdir(parents=True)
        (root / n / "payload" / "lean" / "F.lean").write_text("theorem F.t : True := trivial\n")
        (root / n / "fixture.json").write_text(json.dumps({"stage": "sandbox", "manifest": {"theorems": ["F.t"],
                                               "bounded_computation": False, "slug": "fixture"}, "expect": {"build_verdict": "pass"}}))
    monkeypatch.setattr(run_fixtures, "FIXTURES", root)
    def setup_fails(cmd, timeout_s, on_timeout):
        return ExecResult(70 if is_run(cmd) else 0, "KOGAION_STEP setup\n", False)
    assert run_fixtures.main(["--write-results"], exec_fn=setup_fails) == 1
    out = capsys.readouterr().out
    assert "0/2" in out and out.count("infra:") == 2
    md = (root / "RESULTS.md").read_text()
    assert "| a_infra | sandbox | `pass` | `infra` |" in md and "| b_infra | sandbox | `pass` | `infra` |" in md

def test_module_system_fixture_is_a_module_file():
    # the positive fixture for the module system: `module` header and a `public import`, so the build emits
    # .olean.server / .olean.private parts that the fresh check dir must carry
    text = lean_text("pass_module_system")
    lines = [l for l in text.splitlines() if l.strip()]
    assert lines[0] == "module" and lines[1].startswith("public import Mathlib.")
    assert fixture("pass_module_system").stage == "sandbox"

def test_module_private_bypass_fixture_hides_the_unchecked_proof_in_the_private_level():
    # a module file whose public theorem has a private (non-exported) proof body built with the kernel off:
    # fail:checker proves lean4checker replays the .olean.private level, not just the exported one
    text = lean_text("fail_module_private_bypass")
    lines = [l for l in text.splitlines() if l.strip() and not l.startswith("--")]
    assert lines[0] == "module" and lines[1] == "public import Mathlib.Data.Nat.Basic"
    assert "public theorem Fixture.t : False := by bogus_proof" in text and "@[expose]" not in text
    fx = fixture("fail_module_private_bypass")
    assert fx.stage == "sandbox" and fx.manifest["theorems"] == ["Fixture.t"]
