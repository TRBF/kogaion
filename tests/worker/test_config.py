import pytest
from worker.config import from_env, read_pins, toolchain_string
from tests.worker.conftest import ROOT

def test_from_env_requires_the_four_names():
    with pytest.raises(SystemExit) as e:
        from_env({"KOGAION_API_URL": "https://x"})
    assert "KOGAION_WORKER_KEY" in str(e.value) and "KOGAION_DEPS_DIR" in str(e.value)

def test_from_env_defaults_and_trailing_slash():
    c = from_env({"KOGAION_API_URL": "https://x/", "KOGAION_WORKER_KEY": "k", "KOGAION_LEAN_ROOT": "/opt/l", "KOGAION_DEPS_DIR": "/opt/d"})
    assert c.api_url == "https://x" and c.build_timeout_s == 1800 and c.poll_s == 30
    assert str(c.job_dir) == "/var/lib/kogaion/jobs" and c.podman_image == "docker.io/library/debian:bookworm-slim"

def test_pins_from_the_repo_checkout():
    p = read_pins(ROOT / "lean" / "OpenProblems")
    assert p.lean == "leanprover/lean4:v4.37.0-rc1" and len(p.mathlib_rev) == 40
    assert toolchain_string(p) == f"leanprover/lean4:v4.37.0-rc1 / mathlib {p.mathlib_rev}"
