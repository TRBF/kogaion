"""Worker configuration. Values come from the environment (systemd loads /etc/kogaion/worker.env).
Standard library only."""
import json, os
from dataclasses import dataclass
from pathlib import Path

REQUIRED = ("KOGAION_API_URL", "KOGAION_WORKER_KEY", "KOGAION_LEAN_ROOT", "KOGAION_DEPS_DIR")

@dataclass(frozen=True)
class Config:
    api_url: str
    worker_key: str
    lean_root: Path        # pinned checkout of lean/OpenProblems on main: lakefile.toml, lake-manifest.json, lean-toolchain
    deps_dir: Path         # mounted read-only at /deps: toolchain/, packages/, lean4checker
    job_dir: Path          # per-job build trees, deleted after each job
    podman_image: str
    build_timeout_s: int
    poll_s: int

def from_env(env=None) -> Config:
    env = os.environ if env is None else env
    missing = [k for k in REQUIRED if not env.get(k)]
    if missing:
        raise SystemExit(f"worker: missing environment variables: {', '.join(missing)} (see worker/worker.env.example)")
    return Config(api_url=env["KOGAION_API_URL"].rstrip("/"), worker_key=env["KOGAION_WORKER_KEY"],
                  lean_root=Path(env["KOGAION_LEAN_ROOT"]), deps_dir=Path(env["KOGAION_DEPS_DIR"]),
                  job_dir=Path(env.get("KOGAION_JOB_DIR", "/var/lib/kogaion/jobs")),
                  podman_image=env.get("KOGAION_PODMAN_IMAGE", "docker.io/library/debian:bookworm-slim"),
                  build_timeout_s=int(env.get("KOGAION_BUILD_TIMEOUT_S", "1800")),
                  poll_s=int(env.get("KOGAION_POLL_S", "30")))

@dataclass(frozen=True)
class Pins:
    lean: str
    mathlib_rev: str

def read_pins(lean_root: Path) -> Pins:
    lean = (lean_root / "lean-toolchain").read_text().strip()
    manifest = json.loads((lean_root / "lake-manifest.json").read_text())
    rev = next(p["rev"] for p in manifest["packages"] if p["name"] == "mathlib")
    return Pins(lean=lean, mathlib_rev=rev)

def toolchain_string(p: Pins) -> str:
    return f"{p.lean} / mathlib {p.mathlib_rev}"
