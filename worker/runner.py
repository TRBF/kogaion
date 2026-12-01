"""Trusted runner: lease -> process in the sandbox -> verdict. One job at a time; heartbeat every 60 s.
Run as `python3 -m worker.runner` under systemd (worker/systemd/kogaion-worker.service). Standard library only.

No verdict is ever posted for a job the worker could not judge: a payload whose sha256 does not match, a malformed
lease, an infrastructure failure (pipeline.InfraError) or a bug. The lease then expires and the API re-queues the
job (dead after 3 leases)."""
import base64, binascii, enum, hashlib, signal, sys, threading, time
from .api_client import ApiClient, ApiKeyRejected, ApiUnavailable
from .config import from_env, read_pins
from .pipeline import InfraError, Job, process
from .sandbox import subprocess_exec

HEARTBEAT_S = 60
VERDICT_ATTEMPTS = 4
VERDICT_BACKOFF_S = 5      # 5, 10, 20 s between verdict attempts
MAX_BACKOFF_S = 600        # cap on the lease back-off while the API is unavailable, or while infrastructure is failing
MAX_CONSECUTIVE_INFRA = 5  # after this many infra failures in a row, exit so systemd restarts the process
INFRA_EXIT_CODE = 75       # distinct from the config-error code (2); shows up in the journal
CONFIG_EXIT_CODE = 2       # bad configuration, including a worker key the API keeps rejecting; the unit does not restart on it
MAX_KEY_REJECTIONS = 3     # 401/403 from /worker/lease this many times in a row -> exit CONFIG_EXIT_CODE

class Outcome(enum.Enum):
    """What `handle` did with one leased job."""
    VERDICT_POSTED = "verdict_posted"   # the API accepted a verdict
    NO_VERDICT = "no_verdict"           # nothing to post, or posting failed/was dropped; the lease will expire
    INFRA = "infra"                     # pipeline.InfraError: not the submission's fault, back off before leasing more

def log(msg: str):
    print(time.strftime("%Y-%m-%dT%H:%M:%S%z"), msg, flush=True)

def _post_verdict(api: ApiClient, job: Job, r, sleep) -> bool:
    for attempt in range(VERDICT_ATTEMPTS):
        if attempt:
            sleep(VERDICT_BACKOFF_S * 2 ** (attempt - 1))
        try:
            st, j = api.verdict(job.id, job.lease_token, r.build_verdict, r.toolchain, r.checked_statement, r.axioms, r.log)
        except Exception as e:  # noqa: BLE001 - a transport raise is a network failure, not a crash: retry it
            st, j = 0, {"error": "unexpected", "detail": repr(e)}
        if st == 200:
            log(f"job {job.id}: {r.build_verdict} -> API 200 {j}")
            return True
        if st == 409:
            log(f"job {job.id}: {r.build_verdict} dropped: API 409 {j} (the lease is no longer live; the job will be re-leased)")
            return False
        if st != 0 and st < 500:
            log(f"job {job.id}: {r.build_verdict} rejected by the API: {st} {j}")
            return False
        log(f"job {job.id}: verdict attempt {attempt + 1}/{VERDICT_ATTEMPTS} failed: {st} {j}")
    log(f"job {job.id}: verdict dropped after {VERDICT_ATTEMPTS} attempts; the lease will expire and the job will be re-leased")
    return False

def handle(raw: dict, api: ApiClient, cfg, exec_fn, sleep=time.sleep) -> Outcome:
    """Process one leased job. VERDICT_POSTED iff the API accepted a verdict for it; INFRA iff the pipeline
    raised InfraError (the caller should back off before leasing more); NO_VERDICT otherwise (the lease is
    left to expire, or a verdict was attempted and dropped)."""
    try:
        payload = base64.b64decode(raw["payload_b64"], validate=True)
        job = Job(raw["id"], raw["problem_id"], raw["manifest"], payload, raw["payload_sha256"], raw["lease_token"])
    except (KeyError, TypeError, ValueError, binascii.Error) as e:
        log(f"job {raw.get('id') if isinstance(raw, dict) else '?'}: malformed lease ({e!r}); not building, the lease will expire")
        return Outcome.NO_VERDICT
    if hashlib.sha256(payload).hexdigest() != job.payload_sha256:
        log(f"job {job.id}: payload sha256 mismatch; not building, the lease will expire and the job will be re-queued")
        return Outcome.NO_VERDICT
    log(f"job {job.id}: building ({len(payload)} bytes gzip)")
    try:
        r = process(job, cfg, exec_fn)
    except InfraError as e:
        log(f"job {job.id}: infrastructure failure, no verdict posted (the lease will expire): {e}")
        return Outcome.INFRA
    except Exception as e:  # noqa: BLE001 - a worker bug must never become a verdict
        log(f"job {job.id}: unexpected error, no verdict posted (the lease will expire): {e!r}")
        return Outcome.NO_VERDICT
    return Outcome.VERDICT_POSTED if _post_verdict(api, job, r, sleep) else Outcome.NO_VERDICT

def _lease(api: ApiClient):
    """api.lease(), except any transport-level raise other than ApiUnavailable (e.g. http.client.HTTPException,
    a response body that fails json.JSONDecodeError) is treated the same way: the API could not be reached."""
    try:
        return api.lease()
    except ApiUnavailable:
        raise
    except Exception as e:  # noqa: BLE001 - a lease call must never kill the loop
        raise ApiUnavailable(f"lease: unexpected error {e!r}") from e

def loop(api: ApiClient, cfg, exec_fn=subprocess_exec, sleep=time.sleep, max_polls=None):
    """Poll forever, one job at a time; `max_polls` bounds the number of lease attempts (tests only).
    Backs off on the same capped exponential schedule for API unavailability and for repeated infrastructure
    failures (pipeline.InfraError), so a lasting fault does not burn one lease per queued job. After
    MAX_CONSECUTIVE_INFRA infra failures in a row it exits with INFRA_EXIT_CODE so systemd restarts the
    process and the journal shows a distinct code. A 401/403 on the lease is logged as "worker key rejected"
    and, after MAX_KEY_REJECTIONS in a row, exits with CONFIG_EXIT_CODE: retrying a rejected key forever helps nobody."""
    polls = failures = infra_failures = key_rejections = 0
    while max_polls is None or polls < max_polls:
        polls += 1
        try:
            raw = _lease(api)
        except ApiKeyRejected as e:
            key_rejections += 1
            if key_rejections >= MAX_KEY_REJECTIONS:
                log(f"worker key rejected ({e.status}) {key_rejections} times in a row; check KOGAION_WORKER_KEY and its role; exiting ({CONFIG_EXIT_CODE})")
                raise SystemExit(CONFIG_EXIT_CODE)
            wait = min(cfg.poll_s * 2 ** (key_rejections - 1), MAX_BACKOFF_S)
            log(f"worker key rejected ({e.status}) {key_rejections} in a row, retrying in {wait}s: {e}")
            sleep(wait)
            continue
        except ApiUnavailable as e:
            key_rejections = 0
            failures += 1
            wait = min(cfg.poll_s * 2 ** (failures - 1), MAX_BACKOFF_S)
            log(f"lease failed ({failures} in a row), retrying in {wait}s: {e}")
            sleep(wait)
            continue
        failures = key_rejections = 0
        if raw is None:
            sleep(cfg.poll_s)
            continue
        outcome = handle(raw, api, cfg, exec_fn, sleep=sleep)
        if outcome is Outcome.INFRA:
            infra_failures += 1
            if infra_failures >= MAX_CONSECUTIVE_INFRA:
                log(f"infrastructure failing {infra_failures} times in a row; exiting ({INFRA_EXIT_CODE}) for systemd to restart")
                raise SystemExit(INFRA_EXIT_CODE)
            wait = min(cfg.poll_s * 2 ** (infra_failures - 1), MAX_BACKOFF_S)
            log(f"infrastructure failure ({infra_failures} in a row), backing off {wait}s before leasing more")
            sleep(wait)
        else:
            infra_failures = 0

def heartbeat_forever(api: ApiClient, cfg, stop: threading.Event, interval: float = HEARTBEAT_S):
    while not stop.is_set():
        try:
            p = read_pins(cfg.lean_root)
            if not api.heartbeat(p.lean, p.mathlib_rev):
                log("heartbeat rejected by the API")
        except Exception as e:  # noqa: BLE001 - never let the heartbeat thread die
            log(f"heartbeat error: {e!r}")
        stop.wait(interval)

def _sigterm(signum, frame):
    raise SystemExit(0)   # unwinds through the pipeline's finally (job dir removed); systemd then stops the rest

def main() -> int:
    try:
        cfg = from_env()
        cfg.job_dir.mkdir(parents=True, exist_ok=True)
    except SystemExit as e:
        log(str(e))
        return CONFIG_EXIT_CODE
    except (ValueError, OSError) as e:
        log(f"worker: bad configuration: {e}")
        return CONFIG_EXIT_CODE
    api = ApiClient(cfg.api_url, cfg.worker_key)
    stop = threading.Event()
    threading.Thread(target=heartbeat_forever, args=(api, cfg, stop), daemon=True, name="heartbeat").start()
    signal.signal(signal.SIGTERM, _sigterm)
    log(f"worker started: api {cfg.api_url}, lean root {cfg.lean_root}, deps {cfg.deps_dir}, jobs {cfg.job_dir}")
    try:
        loop(api, cfg)
    finally:
        stop.set()
    return 0

if __name__ == "__main__":
    sys.exit(main())
