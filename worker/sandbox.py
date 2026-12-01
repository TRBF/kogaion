"""The only module that spells `podman`. Flags are the spec's, verbatim. Standard library only.
No environment variable (and never the worker key) is passed into the container: podman run does not
forward the host environment, and this command has no -e/--env/--env-file/--env-host/--secret."""
import logging
import os
import select
import subprocess
import time
from dataclasses import dataclass
from pathlib import Path

log = logging.getLogger(__name__)

MAX_OUTPUT_BYTES = 16 * 1024 * 1024
_READ_CHUNK = 65536
_PROC_WAIT_S = 5     # short wait for the child to exit after on_timeout() kills the container
_RM_TIMEOUT_S = 60   # bound on the `podman rm -f` call itself
_TRUNCATE_SEP = b"\n...[output truncated]...\n"

@dataclass
class ExecResult:
    exit_code: int | None
    output: str
    timed_out: bool
    truncated: bool = False

def container_name(tag: str) -> str:
    return f"kogaion-{tag}"

def podman_command(cfg, job_dir: Path, tag: str) -> list[str]:
    return ["podman", "run", "--rm", "--name", container_name(tag),
            "--network", "none", "--read-only", "--user", "65534", "--cap-drop", "ALL",
            "--security-opt", "no-new-privileges", "--pids-limit", "512", "--memory", "16g", "--cpus", "8",
            "--tmpfs", "/work:size=8g", "--tmpfs", "/tmp:size=1g",
            "-v", f"{cfg.deps_dir}:/deps:ro", "-v", f"{job_dir}:/job:ro",
            cfg.podman_image, "/bin/sh", "/job/run.sh"]

def _wait_or_kill(p: subprocess.Popen) -> None:
    """Reap the process; if it won't die on its own within the kill wait, force it. Never hangs the worker."""
    try:
        p.wait(timeout=_PROC_WAIT_S)
    except subprocess.TimeoutExpired:
        p.kill()
        try:
            p.wait(timeout=_PROC_WAIT_S)
        except subprocess.TimeoutExpired:
            log.warning("process did not exit after kill")

def _finish(p: subprocess.Popen, buf: bytearray, timed_out: bool, truncated: bool) -> ExecResult:
    _wait_or_kill(p)
    exit_code = None if timed_out else p.returncode
    return ExecResult(exit_code, buf.decode("utf-8", errors="replace"), timed_out, truncated)

def subprocess_exec(cmd: list[str], timeout_s: int, on_timeout, max_output_bytes: int = MAX_OUTPUT_BYTES) -> ExecResult:
    """Streams the child's stdout+stderr, bounding memory at `max_output_bytes` and wall clock at `timeout_s`.
    Past either limit, `on_timeout()` is called (it kills the container) and reading stops; the process is then
    waited for with a bounded timeout. Output is always decoded as UTF-8 with replacement, never the locale."""
    deadline = time.monotonic() + timeout_s
    half = max(max_output_bytes // 2, 1)
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    buf = bytearray()
    try:
        while True:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                on_timeout()
                return _finish(p, buf, timed_out=True, truncated=False)
            ready, _, _ = select.select([p.stdout], [], [], min(remaining, 1.0))
            if not ready:
                continue
            chunk = os.read(p.stdout.fileno(), _READ_CHUNK)
            if not chunk:
                break  # EOF: child closed its stdout
            buf.extend(chunk)
            if len(buf) > max_output_bytes:
                buf = bytearray(bytes(buf[:half]) + _TRUNCATE_SEP + bytes(buf[-half:]))
                on_timeout()
                return _finish(p, buf, timed_out=False, truncated=True)
    finally:
        if p.stdout:
            p.stdout.close()
    return _finish(p, buf, timed_out=False, truncated=False)

def run_sandbox(cfg, job_dir: Path, tag: str, exec_fn=subprocess_exec) -> ExecResult:
    def kill():
        try:
            subprocess.run(["podman", "rm", "-f", container_name(tag)],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=_RM_TIMEOUT_S)
        except (subprocess.TimeoutExpired, OSError) as e:
            log.warning("podman rm -f %s failed, worker continuing: %s", container_name(tag), e)
    return exec_fn(podman_command(cfg, job_dir, tag), cfg.build_timeout_s, kill)
