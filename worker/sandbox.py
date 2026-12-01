"""The only module that spells `podman`. Flags are the spec's, verbatim. Standard library only.
No environment variable (and never the worker key) is passed into the container: podman run does not
forward the host environment, and this command has no -e/--env/--env-file/--env-host/--secret."""
import subprocess
from dataclasses import dataclass
from pathlib import Path

@dataclass
class ExecResult:
    exit_code: int | None
    output: str
    timed_out: bool

def container_name(tag: str) -> str:
    return f"kogaion-{tag}"

def podman_command(cfg, job_dir: Path, tag: str) -> list[str]:
    return ["podman", "run", "--rm", "--name", container_name(tag),
            "--network", "none", "--read-only", "--user", "65534", "--cap-drop", "ALL",
            "--security-opt", "no-new-privileges", "--pids-limit", "512", "--memory", "16g", "--cpus", "8",
            "--tmpfs", "/work:size=8g", "--tmpfs", "/tmp:size=1g",
            "-v", f"{cfg.deps_dir}:/deps:ro", "-v", f"{job_dir}:/job:ro",
            cfg.podman_image, "/bin/sh", "/job/run.sh"]

def subprocess_exec(cmd: list[str], timeout_s: int, on_timeout) -> ExecResult:
    try:
        p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace", timeout=timeout_s)
        return ExecResult(p.returncode, p.stdout or "", False)
    except subprocess.TimeoutExpired as e:
        on_timeout()
        out = e.stdout.decode(errors="replace") if isinstance(e.stdout, bytes) else (e.stdout or "")
        return ExecResult(None, out, True)

def run_sandbox(cfg, job_dir: Path, tag: str, exec_fn=subprocess_exec) -> ExecResult:
    def kill():
        subprocess.run(["podman", "rm", "-f", container_name(tag)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return exec_fn(podman_command(cfg, job_dir, tag), cfg.build_timeout_s, kill)
