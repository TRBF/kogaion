"""One job, end to end: validate, extract, pre-reject, build the job dir, run the sandbox, decide.
Shared by the runner (real jobs) and run_fixtures (adversarial suite). Standard library only.

Two kinds of failure, never mixed up:
- the submission's fault (bad manifest, bad payload, pre-reject, import rewrite, any sandbox verdict): `process`
  returns a `Result` with a `fail:*` verdict, which the runner posts;
- infrastructure (pins unreadable, job dir unwritable, podman missing or erroring with 125, run.sh setup exit 70):
  `process` raises `InfraError`. The runner posts nothing, so the lease expires and the API re-queues the job
  (and marks it dead after 3 leases)."""
import json, shutil, time
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from .config import read_pins, toolchain_string
from .extractor import SEGMENT, PayloadError, extract_strict
from .jobdir import DOTTED_NAME, RewriteError, job_tag, write_job_dir
from .prereject import scan
from .sandbox import container_name, run_sandbox, subprocess_exec
from .verdict import V1_SCOPE, decide

MAX_STATEMENT = 65536          # characters; the API's Verdict.checked_statement max_length
LOG_HEAD, LOG_TAIL = 50_000, 850_000
BODY_BUDGET = 1_250_000        # JSON bytes for statement + log; the API's verdict body limit is 1,310,720 (1.25 MiB)
INFRA_EXITS = {70: "run.sh sandbox setup failed (exit 70)", 125: "podman itself failed (exit 125, e.g. name in use or image missing)"}
_RM_TIMEOUT_S = 60

class InfraError(Exception):
    """Not the submission's fault. No verdict may be posted for it."""

class NotAcceptedError(Exception):
    """A well-formed manifest that version 1 does not accept; `cls` is the fail class (decided before the sandbox)."""
    def __init__(self, cls: str, msg: str):
        super().__init__(msg)
        self.cls = cls

@dataclass
class Job:
    id: str
    problem_id: str
    manifest: dict
    payload: bytes
    payload_sha256: str
    lease_token: str

@dataclass
class Result:
    build_verdict: str
    checked_statement: str = ""
    axioms: list = field(default_factory=list)
    toolchain: str = ""
    log: str = ""

def validate_manifest(manifest) -> list[str]:
    if not isinstance(manifest, dict):
        raise PayloadError("manifest must be a JSON object")
    names = manifest.get("theorems")
    if not isinstance(names, list) or not names or not all(isinstance(n, str) for n in names):
        raise PayloadError("manifest.theorems must be a non-empty list of names")
    bad = [n for n in names if not DOTTED_NAME.fullmatch(n)]
    if bad:
        raise PayloadError(f"manifest theorem names must be ASCII Lean names (letters, digits, _ ' ! ? and dots): {[b[:200] for b in bad[:5]]}")
    dups = sorted(n for n, c in Counter(names).items() if c > 1)
    if dups:
        raise PayloadError(f"duplicate theorem names in the manifest: {dups[:5]}")
    slug = manifest.get("slug")
    if not isinstance(slug, str) or not SEGMENT.fullmatch(slug):
        raise PayloadError(f"manifest.slug is missing or not a plain path segment: {str(slug)[:200]!r}")
    if not isinstance(manifest.get("bounded_computation", False), bool):
        raise PayloadError("manifest.bounded_computation must be a boolean")
    if manifest.get("bounded_computation") is True:   # kept in the schema; rejected early so no build time is spent
        raise NotAcceptedError("axioms", f"manifest sets bounded_computation: true; {V1_SCOPE}")
    return names

def _json_len(s: str) -> int:
    """Size of `s` inside a JSON body as the worker sends it (json.dumps, ensure_ascii), without the quotes."""
    return len(json.dumps(s)) - 2

def _fit(s: str, budget: int, from_end: bool) -> str:
    """Longest prefix (or suffix) of `s` whose JSON-encoded size is at most `budget`."""
    lo, hi = 0, min(len(s), budget)          # every char costs >= 1 byte, so more than `budget` chars never fit
    while lo < hi:
        mid = (lo + hi + 1) // 2
        part = s[len(s) - mid:] if from_end else s[:mid]
        if _json_len(part) <= budget:
            lo = mid
        else:
            hi = mid - 1
    return s[len(s) - lo:] if from_end else s[:lo]

def truncate_log(s: str, head: int = LOG_HEAD, tail: int = LOG_TAIL) -> str:
    """Keep a head and a tail of `s`, bounded in JSON-encoded bytes (a non-ASCII or control character costs up to
    12 bytes on the wire), so the result is at most head + tail + ~80 bytes in the verdict body."""
    if len(s) <= head + tail and _json_len(s) <= head + tail:
        return s
    h, t = _fit(s, head, False), _fit(s, tail, True)
    return h + f"\n\n[... {len(s) - len(h) - len(t)} characters truncated by the worker ...]\n\n" + t

def _remove_container(exec_fn, tag: str) -> None:
    """Best effort: a container left by a crashed earlier attempt would make `podman run --name` fail."""
    try:
        exec_fn(["podman", "rm", "-f", container_name(tag)], _RM_TIMEOUT_S, lambda: None)
    except Exception:   # noqa: BLE001 - cleanup must never decide the job
        pass

def process(job: Job, cfg, exec_fn=subprocess_exec) -> Result:
    """Never raises for anything the submission controls; raises InfraError for infrastructure failures."""
    t0 = time.monotonic()
    try:
        toolchain = toolchain_string(read_pins(cfg.lean_root))
    except (OSError, ValueError, KeyError, StopIteration) as e:
        raise InfraError(f"cannot read the pins under KOGAION_LEAN_ROOT ({cfg.lean_root}): {e!r}")
    log = [f"kogaion worker: submission {job.id} toolchain {toolchain}"]

    def result(verdict, msg):
        log.append(msg)
        return Result(verdict, toolchain=toolchain, log=truncate_log("\n".join(log)))

    tag = None
    sandbox_started = False
    try:
        try:
            tag = job_tag(job.id)
            log.append(f"job tag {tag}")
            names = validate_manifest(job.manifest)
            files = extract_strict(job.payload, job.manifest["slug"])
            lean = {p: b.decode("utf-8") for p, b in files.items() if p.startswith("lean/") and p.endswith(".lean")}
            if not lean:
                raise PayloadError("no lean/**/*.lean files in the payload")
            log.append(f"extracted {len(files)} files, {len(lean)} lean modules: {sorted(lean)[:200]}")
            findings = scan(lean)
            if findings:
                return result(f"fail:{findings[0].cls}", "pre-reject:\n" + "\n".join(f"  {f.msg}" for f in findings[:200]))
            shutil.rmtree(Path(cfg.job_dir) / tag, ignore_errors=True)   # left by a crashed earlier attempt
            job_dir = write_job_dir(cfg.job_dir, tag, lean, names, cfg.lean_root)
        except NotAcceptedError as e:
            return result(f"fail:{e.cls}", f"rejected before the sandbox: {e}")
        except PayloadError as e:
            return result("fail:payload", f"payload rejected: {e}")
        except RewriteError as e:
            return result("fail:payload", f"payload rejected: module rewrite failed: {e}")
        except ValueError as e:   # includes UnicodeDecodeError and a non-UUID submission id
            return result("fail:payload", f"payload rejected: {e}")
        except OSError as e:      # includes FileExistsError: the job dir could not be (re)created
            raise InfraError(f"job dir {Path(cfg.job_dir) / tag}: {e!r}")

        _remove_container(exec_fn, tag)
        sandbox_started = True
        try:
            ex = run_sandbox(cfg, job_dir, tag, exec_fn)
        except OSError as e:
            raise InfraError(f"could not run podman: {e!r}")
        if not ex.timed_out and ex.exit_code in INFRA_EXITS:
            raise InfraError(f"{INFRA_EXITS[ex.exit_code]}: {ex.output[-2000:]}")

        v = decide(job.manifest, ex, cfg.build_timeout_s, tag=tag)
        statement = v.checked_statement
        if len(statement) > MAX_STATEMENT:
            marker = f"\n[... truncated by the worker at {MAX_STATEMENT} characters; see log ...]"
            statement = statement[:MAX_STATEMENT - len(marker)] + marker
            log.append(f"checked statement truncated to {MAX_STATEMENT} characters (was {len(v.checked_statement)})")
        log += [f"sandbox exit {ex.exit_code} timed_out={ex.timed_out} truncated={ex.truncated} after {time.monotonic() - t0:.0f}s",
                "", ex.output, "", f"verdict {v.build_verdict}: {v.detail}"]
        scale = min(1.0, (BODY_BUDGET - _json_len(statement)) / (LOG_HEAD + LOG_TAIL))
        text = truncate_log("\n".join(log), int(LOG_HEAD * scale), int(LOG_TAIL * scale))
        return Result(v.build_verdict, statement, list(v.axioms), toolchain, text)
    finally:
        if tag:
            if sandbox_started:   # SIGTERM or any exception once the container may have started: no orphan
                _remove_container(exec_fn, tag)
            shutil.rmtree(Path(cfg.job_dir) / tag, ignore_errors=True)
