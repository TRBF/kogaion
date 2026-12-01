"""Turns the sandbox transcript into a verdict. Only the worker's own markers and the records printed by the
worker-owned, precompiled checker (`/deps/kogaion_check`, worker/lean/kogaion_check) are trusted; the submission's
own prints are never parsed for the result. Standard library only.

Anti-spoofing rule. run.sh prints, in this order and each exactly once, `KOGAION_STEP <s>` then
`KOGAION_EXIT <s> <code>` for s = build, checker, check, each on a fresh line, and stops after the first non-zero
code. A submission can print arbitrary lines during its own build, but cannot remove the real markers that run.sh
prints afterwards. So every line containing `KOGAION_` anywhere (not just at the start, since a step's output may
lack a trailing newline and glue text before a marker) must, in order, be exactly the next expected marker; any
extra, duplicated, out-of-order, malformed (e.g. trailing `\\r`), glued, or post-failure marker makes the whole
transcript untrusted and the verdict `fail:checker`. The only exception: strictly between the real
`KOGAION_STEP check` and `KOGAION_EXIT check`, a line that starts with `KOGAION_<R> ` for R in RECORDS + SIGNALS is a
checker record (its payload may mention anything). Records anywhere else are markers out of place, i.e. a conflict.

Record grammar (one line each, printed by KogaionCheck.lean; RECORDS and SIGNALS are the single source of truth and a
test checks that the Lean source uses exactly these keywords):
  KOGAION_KIND <name> :: theorem|definition|axiom|opaque|quot|inductive|constructor|recursor[ unsafe| partial]
  KOGAION_TYPE <name> :: <readable type>        KOGAION_TYPE_RAW <name> :: <pp.all type>
  KOGAION_TYPE_HASH <name> :: <hex Expr.hash>   KOGAION_AXIOMS <name> ::[ a, b, c]
  KOGAION_MISSING <name>   KOGAION_BADNAME <raw>   KOGAION_ERROR <message>
Every manifest name needs each RECORDS kind exactly once (or one MISSING/BADNAME line)."""
import re
from dataclasses import dataclass, field
from .sandbox import ExecResult

ALLOWED_AXIOMS = {"propext", "Classical.choice", "Quot.sound"}
BOUNDED_AXIOM = "Lean.ofReduceBool"
OOM_EXIT = 137
STEPS = ("build", "checker", "check")
MARKER_PREFIX = "KOGAION_"
EXIT_LINE = re.compile(r"KOGAION_EXIT (build|checker|check) ([0-9]{1,3})")
RECORDS = ("KIND", "TYPE", "TYPE_RAW", "TYPE_HASH", "AXIOMS")   # each exactly once per manifest name
SIGNALS = ("MISSING", "BADNAME", "ERROR")
_RECORD_START = re.compile(r"KOGAION_(?:%s) " % "|".join(RECORDS + SIGNALS))
_RECORD_LINE = re.compile(r"KOGAION_(%s) (\S+) ::(?: (.+))?" % "|".join(RECORDS))
_SIGNAL_LINE = re.compile(r"KOGAION_(%s) (.*)" % "|".join(SIGNALS))
KIND_RE = re.compile(r"(theorem|definition|axiom|opaque|quot|inductive|constructor|recursor)(?: (unsafe|partial))?")
HASH_RE = re.compile(r"[0-9a-f]{1,16}")

@dataclass
class Verdict:
    build_verdict: str
    checked_statement: str = ""
    axioms: list[str] = field(default_factory=list)
    detail: str = ""

class MarkerError(ValueError):
    """The transcript's KOGAION_ markers are not exactly the sequence run.sh emits."""

@dataclass
class Transcript:
    exits: dict[str, int]
    check_section: str  # lines strictly between the real STEP check and EXIT check (or end of output if cut short)

def _fail(cls: str, detail: str) -> Verdict:
    return Verdict(f"fail:{cls}", detail=detail)

def parse_transcript(output: str) -> Transcript:
    """Strict parse of the run.sh markers; raises MarkerError on anything run.sh would not have printed."""
    lines = output.split("\n")
    exits: dict[str, int] = {}
    expected = [(kind, s) for s in STEPS for kind in ("STEP", "EXIT")]
    pos, check_start, check_end = 0, None, None
    for i, line in enumerate(lines):
        if MARKER_PREFIX not in line:
            continue
        if check_start is not None and check_end is None and _RECORD_START.match(line):
            continue   # a checker record inside the real check window; validated by parse_records
        if pos >= len(expected):
            raise MarkerError(f"marker after the final step: {line!r}")
        if exits and any(c != 0 for c in exits.values()):
            raise MarkerError(f"marker after a failed step: {line!r}")
        kind, step = expected[pos]
        if kind == "STEP":
            if line != f"KOGAION_STEP {step}":
                raise MarkerError(f"expected 'KOGAION_STEP {step}', got {line!r}")
            if step == "check":
                check_start = i + 1
        else:
            m = EXIT_LINE.fullmatch(line)
            if not m or m.group(1) != step:
                raise MarkerError(f"expected 'KOGAION_EXIT {step} <code>', got {line!r}")
            exits[step] = int(m.group(2))
            if step == "check":
                check_end = i
        pos += 1
    section = "" if check_start is None else "\n".join(lines[check_start:check_end if check_end is not None else len(lines)])
    return Transcript(exits, section)

def step_exits(output: str) -> dict[str, int]:
    return parse_transcript(output).exits

class RecordError(ValueError):
    """The checker's records do not form one complete, unique set per manifest name; `cls` is the fail class."""
    def __init__(self, cls: str, msg: str, absent: bool = False):
        super().__init__(msg)
        self.cls, self.absent = cls, absent   # absent: records simply missing (no MISSING/BADNAME line said why)

def parse_records(section: str, names: list[str]) -> dict[str, dict[str, str]]:
    """name -> {record kind -> payload} from the check window. Raises RecordError: `checker` for an ERROR line, a
    malformed/duplicate record or a record for a name not in the manifest; `missing_theorem` for MISSING/BADNAME or
    any absent record kind."""
    wanted = set(names)
    recs: dict[str, dict[str, str]] = {n: {} for n in names}
    missing: list[str] = []
    for line in section.split("\n"):
        if not _RECORD_START.match(line):
            continue
        sig = _SIGNAL_LINE.fullmatch(line)
        if sig:
            kind, arg = sig.groups()
            if kind == "ERROR":
                raise RecordError("checker", f"kogaion_check error: {arg[:500]}")
            if arg not in wanted:
                raise RecordError("checker", f"KOGAION_{kind} for a name not in the manifest: {arg[:200]!r}")
            if arg in missing or recs[arg]:
                raise RecordError("checker", f"conflicting records for {arg}")
            missing.append(arg)
            continue
        m = _RECORD_LINE.fullmatch(line)
        if not m:
            raise RecordError("checker", f"malformed checker record: {line[:200]!r}")
        kind, name, payload = m.group(1), m.group(2), m.group(3) or ""
        if name not in wanted:
            raise RecordError("checker", f"KOGAION_{kind} for a name not in the manifest: {name[:200]!r}")
        if kind in recs[name] or name in missing:
            raise RecordError("checker", f"duplicate KOGAION_{kind} record for {name}")
        if kind == "KIND" and not KIND_RE.fullmatch(payload):
            raise RecordError("checker", f"bad KOGAION_KIND payload for {name}: {payload[:100]!r}")
        if kind == "TYPE_HASH" and not HASH_RE.fullmatch(payload):
            raise RecordError("checker", f"bad KOGAION_TYPE_HASH payload for {name}: {payload[:100]!r}")
        if kind in ("TYPE", "TYPE_RAW") and not payload:
            raise RecordError("checker", f"empty KOGAION_{kind} record for {name}")
        if kind == "AXIOMS" and payload and not all(a.strip() for a in payload.split(",")):
            raise RecordError("checker", f"bad KOGAION_AXIOMS list for {name}: {payload[:200]!r}")
        recs[name][kind] = payload
    if missing:
        raise RecordError("missing_theorem", f"kogaion_check found no constant for: {missing}")
    absent = {n: [k for k in RECORDS if k not in recs[n]] for n in names}
    absent = {n: ks for n, ks in absent.items() if ks}
    if absent:
        raise RecordError("missing_theorem", f"no checker records for: {absent}", absent=True)
    return recs

def axioms_in(payload: str) -> set[str]:
    return {a.strip() for a in payload.split(",") if a.strip()}

def decide(manifest: dict, ex: ExecResult, timeout_s: int) -> Verdict:
    if ex.timed_out:
        return _fail("timeout", f"wall clock of {timeout_s}s exceeded; container removed")
    if ex.truncated:
        return _fail("build", "output exceeded 16 MiB")
    try:
        t = parse_transcript(ex.output)
    except MarkerError as e:
        return _fail("checker", f"untrusted transcript (spoofed or conflicting KOGAION_ markers): {e}")
    exits, killed = t.exits, ex.exit_code == OOM_EXIT
    oom_steps = [s for s in STEPS if exits.get(s) == OOM_EXIT]
    if oom_steps:
        return _fail("oom", f"step {oom_steps[0]} exited {OOM_EXIT} (killed, memory limit)")
    if "build" not in exits:
        if killed:
            return _fail("oom", f"container killed ({OOM_EXIT}) before the build finished")
        return _fail("build", f"sandbox produced no build result (podman exit {ex.exit_code})")
    if exits["build"] != 0:
        return _fail("build", f"lake build exited {exits['build']}")
    if exits.get("checker") != 0:
        if "checker" not in exits and killed:
            return _fail("oom", f"container killed ({OOM_EXIT}) during lean4checker")
        return _fail("checker", f"lean4checker exited {exits.get('checker')}")
    check_exit = exits.get("check")
    if check_exit is None and killed:
        return _fail("oom", f"container killed ({OOM_EXIT}) during kogaion_check")
    names = manifest.get("theorems") or []
    if not isinstance(names, list) or not names or not all(isinstance(n, str) and n for n in names):
        return _fail("missing_theorem", "manifest lists no theorem names")
    try:
        recs = parse_records(t.check_section, names)
    except RecordError as e:
        if e.absent and check_exit != 0:
            return _fail("checker", f"kogaion_check exited {check_exit} without its records: {e}")
        return _fail(e.cls, str(e))
    if check_exit != 0:
        return _fail("checker", f"kogaion_check exited {check_exit}")
    if ex.exit_code != 0:
        if killed:
            return _fail("oom", f"container exited {OOM_EXIT} after all steps reported 0")
        return _fail("checker", f"untrusted transcript: all steps reported 0 but the container exited {ex.exit_code}")
    not_thm = {n: recs[n]["KIND"] for n in names if recs[n]["KIND"] != "theorem"}
    if not_thm:
        return _fail("axioms", f"only plain (safe, non-partial) theorems are accepted; got {not_thm}")
    allowed = ALLOWED_AXIOMS | ({BOUNDED_AXIOM} if manifest.get("bounded_computation") is True else set())
    used = set().union(*(axioms_in(recs[n]["AXIOMS"]) for n in names))
    bad = sorted(used - allowed)
    if bad:
        return _fail("axioms", f"disallowed axioms: {bad} (allowed: {sorted(allowed)})")
    statement = "\n".join(f"{n} : {recs[n]['TYPE']}\n  raw: {recs[n]['TYPE_RAW']}\n  hash: {recs[n]['TYPE_HASH']}" for n in names)
    return Verdict("pass", statement, sorted(used), "all gates passed")
