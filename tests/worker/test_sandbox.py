import subprocess, sys
from pathlib import Path
from worker.sandbox import podman_command, run_sandbox, subprocess_exec, ExecResult

def test_podman_command_has_every_spec_flag(cfg, tmp_path):
    cmd = podman_command(cfg, tmp_path / "jobs" / "S1", "S1")
    joined = " ".join(cmd)
    for flag in ["podman run --rm", "--network none", "--read-only", "--user 65534", "--cap-drop ALL",
                 "--security-opt no-new-privileges", "--pids-limit 512", "--memory 16g", "--cpus 8", "--tmpfs /work:size=8g",
                 f"-v {cfg.deps_dir}:/deps:ro", f"-v {tmp_path / 'jobs' / 'S1'}:/job:ro", "--name kogaion-S1"]:
        assert flag in joined, flag
    assert cmd[-3:] == [cfg.podman_image, "/bin/sh", "/job/run.sh"]

def test_subprocess_exec_captures_output_and_exit():
    r = subprocess_exec([sys.executable, "-c", "import sys; print('out'); print('err', file=sys.stderr); sys.exit(3)"], 30, lambda: None)
    assert r.exit_code == 3 and "out" in r.output and "err" in r.output and not r.timed_out

def test_subprocess_exec_timeout_calls_on_timeout():
    killed = []
    r = subprocess_exec([sys.executable, "-c", "import time; print('start', flush=True); time.sleep(5)"], 1, lambda: killed.append(1))
    assert r.timed_out and r.exit_code is None and killed == [1]

def test_run_sandbox_routes_through_exec_fn(cfg, tmp_path):
    seen = {}
    def fake(cmd, timeout_s, on_timeout): seen.update(cmd=cmd, timeout=timeout_s); return ExecResult(0, "x", False)
    assert run_sandbox(cfg, tmp_path / "j", "S1", exec_fn=fake).output == "x"
    assert seen["timeout"] == 1800 and seen["cmd"][0] == "podman"

# --- added: no secrets/env into the container, extra mounts exact ---

def test_podman_command_never_passes_env_or_worker_key(cfg, tmp_path):
    cmd = podman_command(cfg, tmp_path / "jobs" / "S1", "S1")
    assert cfg.worker_key not in cmd and not any(cfg.worker_key in c for c in cmd if c != cfg.podman_image)
    for bad in ("-e", "--env", "--env-file", "--env-host", "--env-merge", "--secret", "--privileged"):
        assert bad not in cmd, bad
    assert not any(c.startswith(("--env", "-e=", "--secret")) for c in cmd)
    joined = " ".join(cmd)
    assert "--tmpfs /tmp:size=1g" in joined
    assert cmd.count("-v") == 2  # only /deps and /job are mounted
    assert cmd[:3] == ["podman", "run", "--rm"]

def test_run_sandbox_on_timeout_removes_named_container(cfg, tmp_path, monkeypatch):
    calls = []
    monkeypatch.setattr(subprocess, "run", lambda c, **kw: calls.append(c))
    def fake(cmd, timeout_s, on_timeout): on_timeout(); return ExecResult(None, "", True)
    assert run_sandbox(cfg, tmp_path / "j", "S1", exec_fn=fake).timed_out
    assert calls == [["podman", "rm", "-f", "kogaion-S1"]]
