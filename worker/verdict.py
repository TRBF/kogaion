"""Turns the sandbox transcript into a verdict. Only the worker's own markers and the worker-written Check file's
output are trusted; the submission's own prints are never parsed for the result. Standard library only.

Anti-spoofing rule. run.sh prints, in this order and each exactly once, `KOGAION_STEP <s>` then
`KOGAION_EXIT <s> <code>` for s = build, checker, check, and stops after the first non-zero code. A submission can
print arbitrary lines during its own build, but cannot remove the real markers that run.sh prints afterwards. So
every line containing `KOGAION_` anywhere (not just at the start, since a step's output may lack a trailing
newline and glue the real marker mid-line) must, in order, be exactly the next expected marker; any extra,
duplicated, out-of-order, malformed (e.g. trailing `\\r`), glued, or post-failure marker makes the whole transcript
untrusted and the verdict `fail:checker`. Theorem statements and axiom lists are
read only between the (validated, unique)
`KOGAION_STEP check` and `KOGAION_EXIT check` lines, i.e. from the worker's compile of Check<tag>.lean."""
import re
from dataclasses import dataclass, field
from .sandbox import ExecResult

ALLOWED_AXIOMS = {"propext", "Classical.choice", "Quot.sound"}
BOUNDED_AXIOM = "Lean.ofReduceBool"
OOM_EXIT = 137
STEPS = ("build", "checker", "check")
MARKER_PREFIX = "KOGAION_"
EXIT_LINE = re.compile(r"KOGAION_EXIT (build|checker|check) ([0-9]{1,3})")
AXIOMS_LINE = re.compile(r"^'(.+)' (?:depends on axioms: \[([^\]]*)\]|does not depend on any axioms)$", re.M)
MISSING_HINTS = ("unknown identifier", "unknown constant")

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
    check_section: str  # lines strictly between the real STEP check and EXIT check (or end of output if truncated)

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

def check_blocks(check_output: str, names: list[str]) -> dict[str, str]:
    """Verbatim `#check @name` blocks: the `name : ...` line plus its indented continuation lines. First wins."""
    lines = check_output.split("\n")
    blocks, i = {}, 0
    while i < len(lines):
        head = next((n for n in names if lines[i].startswith(n + " :")), None)
        if head is None or head in blocks:
            i += 1; continue
        j = i + 1
        while j < len(lines) and lines[j][:1] in (" ", "\t") and lines[j].strip():
            j += 1
        blocks[head] = "\n".join(lines[i:j])
        i = j
    return blocks

def axioms_of(check_output: str) -> dict[str, set[str]]:
    out = {}
    for m in AXIOMS_LINE.finditer(check_output):
        out[m.group(1)] = {a.strip() for a in (m.group(2) or "").split(",") if a.strip()}
    return out

def _duplicates(section: str, names: list[str]) -> list[str]:
    """Names with more than one `#check` head line or more than one `#print axioms` line in the Check output."""
    lines = section.split("\n")
    heads = {n: sum(1 for l in lines if l.startswith(n + " :")) for n in names}
    axs: dict[str, int] = {}
    for m in AXIOMS_LINE.finditer(section):
        axs[m.group(1)] = axs.get(m.group(1), 0) + 1
    return [n for n in names if heads[n] > 1 or axs.get(n, 0) > 1]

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
    section = t.check_section
    if exits.get("check") != 0:
        if "check" not in exits and killed:
            return _fail("oom", f"container killed ({OOM_EXIT}) during the Check file")
        if any(h in section for h in MISSING_HINTS):
            return _fail("missing_theorem", "a manifest name does not resolve (see unknown identifier/constant above)")
        return _fail("build", f"Check file exited {exits.get('check')}")
    if ex.exit_code != 0:
        if killed:
            return _fail("oom", f"container exited {OOM_EXIT} after all steps reported 0")
        return _fail("checker", f"untrusted transcript: all steps reported 0 but the container exited {ex.exit_code}")
    names = manifest.get("theorems") or []
    if not isinstance(names, list) or not names or not all(isinstance(n, str) and n for n in names):
        return _fail("missing_theorem", "manifest lists no theorem names")
    dups = _duplicates(section, names)
    if dups:
        return _fail("checker", f"untrusted Check output: duplicated #check/#print axioms output for {dups}")
    blocks, ax = check_blocks(section, names), axioms_of(section)
    missing = [n for n in names if n not in blocks or n not in ax]
    if missing:
        return _fail("missing_theorem", f"no #check/#print axioms output for: {missing}")
    allowed = ALLOWED_AXIOMS | ({BOUNDED_AXIOM} if manifest.get("bounded_computation") is True else set())
    used = set().union(*(ax[n] for n in names))
    bad = sorted(used - allowed)
    if bad:
        return _fail("axioms", f"disallowed axioms: {bad} (allowed: {sorted(allowed)})")
    return Verdict("pass", "\n\n".join(blocks[n] for n in names), sorted(used), "all gates passed")
