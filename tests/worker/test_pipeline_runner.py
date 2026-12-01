import base64, hashlib, json, threading, time
from pathlib import Path
import pytest
from tests.worker.conftest import ROOT
from tests.worker.test_extractor import tgz
from tests.worker.test_verdict import recs
from worker.pipeline import Job, InfraError, process, validate_manifest, truncate_log, MAX_STATEMENT
from worker.extractor import PayloadError
from worker.jobdir import job_tag
from worker.config import read_pins
from worker.sandbox import ExecResult
from worker import pipeline, runner
from worker.api_client import ApiClient, ApiUnavailable
from worker.runner import Outcome

SID = "3f9a1b2c-4d5e-4f60-8a71-9b82c93d04e5"
TAG = job_tag(SID)
GOOD = tgz([("lean/Foo.lean", b"import Mathlib\ntheorem Foo.t : True := trivial\n")])
PRE = "KOGAION_STEP build\nKOGAION_EXIT build 0\nKOGAION_STEP checker\nKOGAION_EXIT checker 0\n"
PASS_LOG = PRE + "KOGAION_STEP check\n" + recs("Foo.t", axioms="") + "KOGAION_EXIT check 0\n"
VERDICT_BODY_LIMIT = 1_310_720   # api/app.py
API_LOG_MAX_CHARS = 1_000_000    # api/routes/worker.py Verdict.log

def job(payload=GOOD, **m):
    manifest = {"theorems": ["Foo.t"], "bounded_computation": False, "slug": "p1", **m}
    return Job(SID, "pid", manifest, payload, hashlib.sha256(payload).hexdigest(), "tok")

def is_run(cmd): return cmd[:2] == ["podman", "run"]

def fake_exec(output=PASS_LOG, exit_code=0, calls=None):
    def f(cmd, timeout_s, on_timeout):
        if calls is not None:
            calls.append(cmd)
        return ExecResult(exit_code, output, False) if is_run(cmd) else ExecResult(1, "no such container", False)
    return f

def boom(cmd, timeout_s, on_timeout):
    raise AssertionError(f"podman must not run: {cmd}")

def json_len(s): return len(json.dumps(s)) - 2

# ---- validate_manifest ----

def test_validate_manifest_accepts_ascii_dotted_names():
    assert validate_manifest({"theorems": ["A.b'", "Nat.succ_le_succ", "X.y!", "X.z?"], "slug": "p1"}) == ["A.b'", "Nat.succ_le_succ", "X.y!", "X.z?"]
    assert validate_manifest({"theorems": ["A.b"], "slug": "p1", "bounded_computation": False}) == ["A.b"]

def test_validate_manifest_rejects_bounded_computation_in_v1():
    from worker.pipeline import NotAcceptedError
    with pytest.raises(NotAcceptedError) as e:
        validate_manifest({"theorems": ["A.b"], "slug": "p1", "bounded_computation": True})
    assert e.value.cls == "axioms" and "not accepted in version 1" in str(e.value) and "native_decide" in str(e.value)
    with pytest.raises(PayloadError):   # still a schema error first: the flag must be a bool
        validate_manifest({"theorems": ["A.b"], "slug": "p1", "bounded_computation": "true"})

def test_bounded_computation_true_fails_axioms_before_the_sandbox(cfg):
    r = process(job(bounded_computation=True), cfg, boom)
    assert r.build_verdict == "fail:axioms" and "not accepted in version 1" in r.log and r.axioms == []

def test_validate_manifest_duplicate_check_lists_all_dup_names_sorted():
    with pytest.raises(PayloadError) as e:
        validate_manifest({"theorems": ["B.b", "B.b", "A.a", "A.a", "C.c"], "slug": "p1"})
    msg = str(e.value)
    assert "A.a" in msg and "B.b" in msg and "C.c" not in msg
    assert msg.index("A.a") < msg.index("B.b")

@pytest.mark.parametrize("bad", [
    {"theorems": [], "slug": "p1"}, {"theorems": ["Fixture.goldbаch"], "slug": "p1"}, {"theorems": "A.b", "slug": "p1"},
    {"theorems": ["has space"], "slug": "p1"}, {"theorems": ["A.b"], "slug": "p1", "bounded_computation": "yes"},
    {"theorems": ["A.b", "A.b"], "slug": "p1"}, {"theorems": ["A.b\n"], "slug": "p1"}, {"theorems": [3], "slug": "p1"},
    {"theorems": ["A.b"]}, {"theorems": ["A.b"], "slug": "../x"}, {"theorems": ["A.b"], "slug": ".hidden"}, ["A.b"], None,
])
def test_validate_manifest_rejects(bad):
    with pytest.raises(PayloadError):
        validate_manifest(bad)

# ---- truncate_log ----

def test_truncate_log_keeps_head_and_tail():
    s = "H" * 100 + "M" * 100 + "T" * 100
    t = truncate_log(s, head=10, tail=10)
    assert t.startswith("H" * 10) and t.endswith("T" * 10) and "truncated" in t and "M" not in t
    assert truncate_log("short") == "short"

def test_truncate_log_bounds_the_json_encoded_size_not_just_characters():
    for ch in ("é", "\x01", "𝔽", "a"):
        t = truncate_log(ch * 1_200_000)
        assert json_len(t) <= 50_000 + 850_000 + 200 and len(t) <= API_LOG_MAX_CHARS, ch
        assert t.startswith(ch) and t.endswith(ch)
    t = truncate_log("\x01" * 600_000)   # under head + tail characters, but 3.6 MB of JSON
    assert json_len(t) <= 50_000 + 850_000 + 200 and "truncated" in t

def test_huge_non_ascii_output_still_fits_the_verdict_body_limit(cfg):
    big = PRE + "KOGAION_STEP check\n" + "𝔽\x01é" * 1_500_000 + "\n" + recs("Foo.t", axioms="") + "KOGAION_EXIT check 0\n"
    r = process(job(), cfg, exec_fn=fake_exec(big))
    body = {"id": SID, "lease_token": "tok-123", "build_verdict": r.build_verdict, "toolchain": r.toolchain,
            "checked_statement": r.checked_statement, "axioms": r.axioms, "log": r.log}
    assert r.build_verdict == "pass" and len(json.dumps(body).encode()) <= VERDICT_BODY_LIMIT
    assert len(r.log) <= API_LOG_MAX_CHARS and len(r.checked_statement) <= MAX_STATEMENT

def test_huge_statement_shrinks_the_log_budget(cfg):
    ty = "𝔽" * 200_000
    out = PRE + "KOGAION_STEP check\n" + recs("Foo.t", ty=ty, raw=ty, axioms="") + "KOGAION_EXIT check 0\n" + "é" * 2_000_000
    r = process(job(), cfg, exec_fn=fake_exec(out, exit_code=0))
    body = {"id": SID, "lease_token": "tok", "build_verdict": r.build_verdict, "toolchain": r.toolchain,
            "checked_statement": r.checked_statement, "axioms": r.axioms, "log": r.log}
    assert len(r.checked_statement) <= MAX_STATEMENT and len(json.dumps(body).encode()) <= VERDICT_BODY_LIMIT
    assert "checked statement truncated" in r.log

def test_checked_statement_truncation_leaves_a_visible_marker(cfg):
    ty = "x" * (MAX_STATEMENT + 500)
    out = PRE + "KOGAION_STEP check\n" + recs("Foo.t", ty=ty, raw=ty, axioms="") + "KOGAION_EXIT check 0\n"
    r = process(job(), cfg, exec_fn=fake_exec(out))
    marker = f"[... truncated by the worker at {MAX_STATEMENT} characters; see log ...]"
    assert len(r.checked_statement) <= MAX_STATEMENT
    assert r.checked_statement.endswith(marker)
    assert "checked statement truncated" in r.log

# ---- process ----

def test_process_pass_runs_sandbox_and_cleans_up(cfg):
    calls = []
    r = process(job(), cfg, exec_fn=fake_exec(calls=calls))
    assert r.build_verdict == "pass" and r.checked_statement.startswith("Foo.t : True\n  raw: True") and r.axioms == []
    assert r.toolchain == "leanprover/lean4:v4.37.0-rc1 / mathlib " + read_pins(cfg.lean_root).mathlib_rev and "all gates passed" in r.log
    runs = [c for c in calls if is_run(c)]
    assert len(runs) == 1 and "--network" in runs[0] and not any(cfg.job_dir.iterdir())
    assert calls.index(["podman", "rm", "-f", f"kogaion-{TAG}"]) < calls.index(runs[0])   # leftover container removed first

def test_process_payload_prereject_and_rewrite_failures_never_reach_podman(cfg):
    assert process(job(payload=b"junk"), cfg, exec_fn=boom).build_verdict == "fail:payload"
    assert process(job(tgz([("writeup.tex", b"x")])), cfg, exec_fn=boom).build_verdict == "fail:payload"
    r = process(job(tgz([("lean/Foo.lean", b"theorem Foo.t : True := by sorry\n")])), cfg, exec_fn=boom)
    assert r.build_verdict == "fail:axioms" and "lean/Foo.lean:1" in r.log
    r = process(job(tgz([("lean/Foo.lean", b"import Nope.X\n")])), cfg, exec_fn=boom)
    assert r.build_verdict == "fail:payload" and "unresolved import Nope.X" in r.log
    assert process(job(theorems=["Foo.tа"]), cfg, exec_fn=boom).build_verdict == "fail:payload"
    assert process(job(slug="../x"), cfg, exec_fn=boom).build_verdict == "fail:payload"
    r = process(Job("not-a-uuid", "pid", job().manifest, GOOD, "x", "tok"), cfg, exec_fn=boom)
    assert r.build_verdict == "fail:payload" and r.toolchain.startswith("leanprover/lean4:")
    assert not cfg.job_dir.exists() or not any(cfg.job_dir.iterdir())

def test_stale_tag_dir_from_a_crashed_attempt_is_removed(cfg):
    stale = cfg.job_dir / TAG
    (stale / "OpenProblems").mkdir(parents=True)
    (stale / "run.sh").write_text("echo planted\n")
    calls = []
    assert process(job(), cfg, exec_fn=fake_exec(calls=calls)).build_verdict == "pass"
    assert not stale.exists() and ["podman", "rm", "-f", f"kogaion-{TAG}"] in calls

def test_failing_container_cleanup_is_best_effort(cfg):
    def f(cmd, timeout_s, on_timeout):
        if not is_run(cmd):
            raise OSError("podman rm exploded")
        return ExecResult(0, PASS_LOG, False)
    assert process(job(), cfg, exec_fn=f).build_verdict == "pass"

@pytest.mark.parametrize("code", [70, 125])
def test_infrastructure_exit_codes_raise_and_clean_up(cfg, code):
    with pytest.raises(InfraError) as e:
        process(job(), cfg, exec_fn=fake_exec("Error: name in use\n", exit_code=code))
    assert str(code) in str(e.value) and not any(cfg.job_dir.iterdir())

def test_job_dir_os_errors_are_infrastructure(cfg, monkeypatch):
    def nope(*a, **k): raise FileExistsError("job dir still there")
    monkeypatch.setattr(pipeline, "write_job_dir", nope)
    with pytest.raises(InfraError):
        process(job(), cfg, exec_fn=boom)

def test_missing_podman_and_missing_pins_are_infrastructure(cfg, tmp_path):
    def nopodman(cmd, timeout_s, on_timeout): raise FileNotFoundError("podman")
    with pytest.raises(InfraError):
        process(job(), cfg, exec_fn=nopodman)
    import dataclasses
    with pytest.raises(InfraError):
        process(job(), dataclasses.replace(cfg, lean_root=tmp_path / "nowhere"), exec_fn=boom)

def test_timeout_is_a_verdict_not_infrastructure(cfg):
    def f(cmd, timeout_s, on_timeout): return ExecResult(None, "KOGAION_STEP build\n", True) if is_run(cmd) else ExecResult(0, "", False)
    assert process(job(), cfg, exec_fn=f).build_verdict == "fail:timeout"

def test_container_removed_in_finally_if_exception_after_sandbox_started(cfg):
    calls = []
    def f(cmd, timeout_s, on_timeout):
        calls.append(cmd)
        if is_run(cmd):
            raise RuntimeError("boom after the container started")
        return ExecResult(0, "", False)
    with pytest.raises(RuntimeError):
        process(job(), cfg, exec_fn=f)
    assert calls.count(["podman", "rm", "-f", f"kogaion-{TAG}"]) >= 2   # leftover cleanup, then the finally cleanup
    assert not any(cfg.job_dir.iterdir())

# ---- runner ----

class FakeTransport:
    def __init__(self, lease_responses=(), verdict_responses=(), heartbeat_raises=False):
        self.leases, self.verdict_responses = list(lease_responses), list(verdict_responses)
        self.verdicts, self.heartbeats, self.heartbeat_raises = [], [], heartbeat_raises
    def __call__(self, method, url, body, headers):
        if url.endswith("/worker/lease"):
            return self.leases.pop(0) if self.leases else (204, None)
        if url.endswith("/worker/verdict"):
            self.verdicts.append(body)
            return self.verdict_responses.pop(0) if self.verdict_responses else (200, {"ok": True, "accepted": False})
        if url.endswith("/worker/heartbeat"):
            self.heartbeats.append(body)
            if self.heartbeat_raises:
                raise RuntimeError("transport blew up")
            return 200, {"ok": True}
        return 404, {}

def api_for(cfg, t): return ApiClient(cfg.api_url, cfg.worker_key, transport=t)

def _raw(payload=GOOD, sha=None, **m):
    return {"id": SID, "problem_id": "pid", "manifest": {"theorems": ["Foo.t"], "bounded_computation": False, "slug": "p1", **m},
            "payload_b64": base64.b64encode(payload).decode(), "payload_sha256": sha or hashlib.sha256(payload).hexdigest(),
            "lease_until": "2026-12-01T00:45:00+00:00", "lease_token": "tok-123"}

def test_loop_once_posts_verdict_with_lease_token(cfg):
    t = FakeTransport([(200, _raw())])
    runner.loop(api_for(cfg, t), cfg, exec_fn=fake_exec(), sleep=lambda s: None, max_polls=1)
    assert len(t.verdicts) == 1 and t.verdicts[0]["lease_token"] == "tok-123" and t.verdicts[0]["build_verdict"] == "pass"
    assert t.verdicts[0]["id"] == SID and t.verdicts[0]["axioms"] == []

def test_payload_error_posts_fail_payload_with_the_lease_token(cfg):
    t = FakeTransport()
    assert runner.handle(_raw(theorems=["Foo.tа"]), api_for(cfg, t), cfg, boom, sleep=lambda s: None) is Outcome.VERDICT_POSTED
    assert [(v["build_verdict"], v["lease_token"]) for v in t.verdicts] == [("fail:payload", "tok-123")]
    assert "payload rejected" in t.verdicts[0]["log"]

def test_sha_mismatch_and_bad_base64_leave_the_lease_to_expire(cfg):
    t = FakeTransport()
    assert runner.handle(_raw(sha="0" * 64), api_for(cfg, t), cfg, boom) is Outcome.NO_VERDICT
    bad = {**_raw(), "payload_b64": "!!not base64!!"}
    assert runner.handle(bad, api_for(cfg, t), cfg, boom) is Outcome.NO_VERDICT
    missing = {k: v for k, v in _raw().items() if k != "lease_token"}
    assert runner.handle(missing, api_for(cfg, t), cfg, boom) is Outcome.NO_VERDICT
    assert t.verdicts == []

@pytest.mark.parametrize("code", [70, 125])
def test_infrastructure_failure_posts_no_verdict(cfg, code):
    t = FakeTransport()
    assert runner.handle(_raw(), api_for(cfg, t), cfg, fake_exec("Error\n", exit_code=code)) is Outcome.INFRA
    assert t.verdicts == [] and not any(cfg.job_dir.iterdir())

def test_unexpected_exception_posts_no_verdict(cfg, monkeypatch):
    def bug(*a, **k): raise RuntimeError("bug")
    monkeypatch.setattr(runner, "process", bug)
    t = FakeTransport()
    assert runner.handle(_raw(), api_for(cfg, t), cfg, boom) is Outcome.NO_VERDICT and t.verdicts == []

def test_stale_lease_409_is_dropped_without_retry(cfg):
    t = FakeTransport(verdict_responses=[(409, {"error": "no_live_lease"})])
    slept = []
    assert runner.handle(_raw(), api_for(cfg, t), cfg, fake_exec(), sleep=slept.append) is Outcome.NO_VERDICT
    assert len(t.verdicts) == 1 and slept == []

def test_verdict_5xx_and_network_errors_are_retried_with_backoff(cfg):
    t = FakeTransport(verdict_responses=[(503, {"error": "db"}), (0, {"error": "network"}), (200, {"ok": True, "accepted": True})])
    slept = []
    assert runner.handle(_raw(), api_for(cfg, t), cfg, fake_exec(), sleep=slept.append) is Outcome.VERDICT_POSTED
    assert len(t.verdicts) == 3 and slept == [5, 10] and t.verdicts[0] == t.verdicts[2]

def test_verdict_persistent_5xx_is_dropped_after_a_few_tries(cfg):
    t = FakeTransport(verdict_responses=[(502, None)] * 10)
    slept = []
    assert runner.handle(_raw(), api_for(cfg, t), cfg, fake_exec(), sleep=slept.append) is Outcome.NO_VERDICT
    assert len(t.verdicts) == runner.VERDICT_ATTEMPTS and len(slept) == runner.VERDICT_ATTEMPTS - 1

def test_post_verdict_raising_is_treated_as_a_retryable_network_failure(cfg):
    calls = []
    def flaky(method, url, body, headers):
        if url.endswith("/worker/verdict"):
            calls.append(1)
            if len(calls) == 1:
                raise RuntimeError("transport blew up")
            return 200, {"ok": True, "accepted": True}
        return 404, {}
    api = ApiClient(cfg.api_url, cfg.worker_key, transport=flaky)
    slept = []
    assert runner.handle(_raw(), api, cfg, fake_exec(), sleep=slept.append) is Outcome.VERDICT_POSTED
    assert len(calls) == 2 and slept == [5]

def test_lease_wraps_arbitrary_exceptions_as_api_unavailable(cfg):
    def boom_transport(method, url, body, headers): raise ValueError("bad json body")
    api = ApiClient(cfg.api_url, cfg.worker_key, transport=boom_transport)
    with pytest.raises(ApiUnavailable):
        runner._lease(api)

def test_loop_treats_non_api_unavailable_lease_exceptions_as_unavailable(cfg):
    calls = []
    def flaky_transport(method, url, body, headers):
        calls.append(url)
        if url.endswith("/worker/lease"):
            if len(calls) == 1:
                raise ValueError("bad json body")
            return 204, None
        return 404, {}
    api = ApiClient(cfg.api_url, cfg.worker_key, transport=flaky_transport)
    slept = []
    runner.loop(api, cfg, exec_fn=boom, sleep=slept.append, max_polls=2)
    assert slept == [cfg.poll_s, cfg.poll_s]

def test_loop_backs_off_after_infra_failure_without_posting(cfg):
    t = FakeTransport([(200, _raw()), (200, _raw())])
    def f(cmd, timeout_s, on_timeout):
        return ExecResult(70, "Error\n", False) if is_run(cmd) else ExecResult(0, "", False)
    slept = []
    runner.loop(api_for(cfg, t), cfg, exec_fn=f, sleep=slept.append, max_polls=2)
    assert slept[0] == cfg.poll_s   # a sleep happens between the two leases
    assert t.verdicts == []

def test_loop_infra_backoff_grows_and_resets_on_a_successful_handle(cfg):
    t = FakeTransport([(200, _raw())] * 4)
    codes = iter([70, 70, 70, 0])
    def f(cmd, timeout_s, on_timeout):
        return ExecResult(next(codes), PASS_LOG, False) if is_run(cmd) else ExecResult(0, "", False)
    slept = []
    runner.loop(api_for(cfg, t), cfg, exec_fn=f, sleep=slept.append, max_polls=4)
    assert slept == [cfg.poll_s, cfg.poll_s * 2, cfg.poll_s * 4]
    assert [v["build_verdict"] for v in t.verdicts] == ["pass"]

def test_loop_exits_with_a_distinct_code_after_5_consecutive_infra_failures(cfg):
    t = FakeTransport([(200, _raw())] * 5)
    def f(cmd, timeout_s, on_timeout):
        return ExecResult(70, "Error\n", False) if is_run(cmd) else ExecResult(0, "", False)
    with pytest.raises(SystemExit) as e:
        runner.loop(api_for(cfg, t), cfg, exec_fn=f, sleep=lambda s: None, max_polls=10)
    assert e.value.code == runner.INFRA_EXIT_CODE == 75
    assert t.verdicts == []

def test_loop_sleeps_on_empty_queue_and_api_errors(cfg):
    slept = []
    t = FakeTransport([(503, {"error": "db"}), (204, None)])
    runner.loop(api_for(cfg, t), cfg, exec_fn=None, sleep=slept.append, max_polls=2)   # 503 -> sleep; 204 -> sleep
    assert slept == [cfg.poll_s, cfg.poll_s]

def test_loop_backs_off_on_repeated_api_errors_and_resets(cfg):
    slept = []
    t = FakeTransport([(503, {})] * 3 + [(204, None), (500, {})] + [(503, {})] * 20)
    runner.loop(api_for(cfg, t), cfg, exec_fn=None, sleep=slept.append, max_polls=25)
    assert slept[:5] == [30, 60, 120, 30, 30] and max(slept) == runner.MAX_BACKOFF_S

def test_loop_with_max_polls_on_an_empty_queue(cfg):
    slept = []
    t = FakeTransport()
    runner.loop(api_for(cfg, t), cfg, exec_fn=boom, sleep=slept.append, max_polls=3)
    assert slept == [cfg.poll_s] * 3 and t.verdicts == []

def test_loop_processes_one_job_at_a_time_and_survives_infrastructure_failures(cfg):
    t = FakeTransport([(200, _raw()), (200, _raw())])
    codes = iter([70, 0])
    def f(cmd, timeout_s, on_timeout):
        return ExecResult(next(codes), PASS_LOG, False) if is_run(cmd) else ExecResult(0, "", False)
    runner.loop(api_for(cfg, t), cfg, exec_fn=f, sleep=lambda s: None, max_polls=2)
    assert [v["build_verdict"] for v in t.verdicts] == ["pass"]

def test_heartbeat_thread_sends_pins_and_stops(cfg):
    t = FakeTransport(); stop = threading.Event()
    th = threading.Thread(target=runner.heartbeat_forever, args=(api_for(cfg, t), cfg, stop), kwargs={"interval": 0.05}, daemon=True)
    th.start(); time.sleep(0.2); stop.set(); th.join(timeout=2)
    p = read_pins(cfg.lean_root)
    assert not th.is_alive() and len(t.heartbeats) >= 2 and t.heartbeats[0] == {"lean": p.lean, "mathlib_rev": p.mathlib_rev}

def test_heartbeat_thread_survives_errors(cfg):
    t = FakeTransport(heartbeat_raises=True); stop = threading.Event()
    th = threading.Thread(target=runner.heartbeat_forever, args=(api_for(cfg, t), cfg, stop), kwargs={"interval": 0.02}, daemon=True)
    th.start(); time.sleep(0.15); stop.set(); th.join(timeout=2)
    assert not th.is_alive() and len(t.heartbeats) >= 2

def test_heartbeat_interval_default_is_60_seconds():
    import inspect
    assert inspect.signature(runner.heartbeat_forever).parameters["interval"].default == 60

def test_main_exits_non_zero_on_config_errors(monkeypatch):
    for k in ("KOGAION_API_URL", "KOGAION_WORKER_KEY", "KOGAION_LEAN_ROOT", "KOGAION_DEPS_DIR"):
        monkeypatch.delenv(k, raising=False)
    assert runner.main() != 0
    for k in ("KOGAION_API_URL", "KOGAION_WORKER_KEY", "KOGAION_LEAN_ROOT", "KOGAION_DEPS_DIR"):
        monkeypatch.setenv(k, "x")
    monkeypatch.setenv("KOGAION_POLL_S", "soon")
    assert runner.main() != 0

# ---- systemd unit ----

def test_systemd_unit_is_a_plain_user_unit():
    unit = (ROOT / "worker" / "systemd" / "kogaion-worker.service").read_text()
    for line in ("ExecStart=/usr/bin/python3 -m worker.runner", "WorkingDirectory=/opt/kogaion/kogaion",
                 "EnvironmentFile=/etc/kogaion/worker.env", "Restart=always", "RestartSec=10", "WantedBy=default.target"):
        assert line in unit.splitlines(), line
    directives = [l.split("=")[0] for l in unit.splitlines() if l and not l.startswith("#")]
    for bad in ("User", "ProtectSystem", "MemoryDenyWriteExecute", "PrivateUsers", "PrivateTmp", "NoNewPrivileges"):
        assert bad not in directives, bad

def test_process_binds_the_verdict_to_this_jobs_tag(cfg):
    other = "OpenProblems.Sub.S000000000000.Foo"
    out = PRE + "KOGAION_STEP check\n" + recs("Foo.t", axioms="", consts=f"X.y@{other}") + "KOGAION_LOCAL_DEF X.y :: definition : Prop := True\nKOGAION_EXIT check 0\n"
    r = process(job(), cfg, exec_fn=fake_exec(out))
    assert r.build_verdict == "fail:checker" and TAG in r.log
    ok = PRE + "KOGAION_STEP check\n" + recs("Foo.t", axioms="", consts=f"X.y@OpenProblems.Sub.{TAG}.Foo") + "KOGAION_LOCAL_DEF X.y :: definition : Prop := True\nKOGAION_EXIT check 0\n"
    assert process(job(), cfg, exec_fn=fake_exec(ok)).build_verdict == "pass"

# ---- final review: a rejected worker key is a configuration error, not an outage ----

@pytest.mark.parametrize("status", [401, 403])
def test_rejected_worker_key_is_logged_distinctly_and_exits_with_the_config_code(cfg, capsys, status):
    t = FakeTransport([(status, {"error": "unauthorized"})] * 10)
    slept = []
    with pytest.raises(SystemExit) as e:
        runner.loop(api_for(cfg, t), cfg, exec_fn=boom, sleep=slept.append, max_polls=10)
    assert e.value.code == runner.CONFIG_EXIT_CODE == 2
    assert len(slept) == runner.MAX_KEY_REJECTIONS - 1 == 2 and t.leases == [(status, {"error": "unauthorized"})] * 7
    out = capsys.readouterr().out
    assert out.count("worker key rejected") == 3 and f"({status})" in out

def test_key_rejection_streak_resets_on_any_other_lease_result(cfg):
    t = FakeTransport([(401, {}), (401, {}), (204, None), (401, {}), (401, {}), (503, {}), (401, {}), (401, {})])
    runner.loop(api_for(cfg, t), cfg, exec_fn=boom, sleep=lambda s: None, max_polls=8)   # never three in a row: no exit

def test_systemd_unit_stops_on_the_config_exit_code_and_has_no_ignored_network_target():
    unit = (ROOT / "worker" / "systemd" / "kogaion-worker.service").read_text()
    directives = [l for l in unit.splitlines() if l and not l.startswith("#")]
    assert "RestartPreventExitStatus=2" in directives
    assert not any(l.startswith(("After=", "Wants=")) and "network-online" in l for l in directives)
