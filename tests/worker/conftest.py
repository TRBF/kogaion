import sys
from pathlib import Path
import pytest
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from worker.config import Config  # noqa: E402

@pytest.fixture
def cfg(tmp_path):
    return Config(api_url="https://api.example.test", worker_key="wk", lean_root=ROOT / "lean" / "OpenProblems",
                  deps_dir=tmp_path / "deps", job_dir=tmp_path / "jobs", podman_image="docker.io/library/debian:bookworm-slim",
                  build_timeout_s=1800, poll_s=30)
