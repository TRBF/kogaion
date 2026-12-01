"""Fast textual pre-reject. Not a security boundary (the sandbox and the kernel are); it gives a clear
message early, with the same verdict class the sandbox would produce. Standard library only.

Known limitation: strip_comments does not understand Lean string literals, so `--`/`/- -/` markers
inside a string (e.g. a path or shell command passed to a program) are still treated as comments and
stripped. That is deliberately over-strict (it can only make us under-scan, never over-scan a real
comment as code) and is fine for a pre-reject heuristic that the sandbox always re-checks for real.
"""
import re
from dataclasses import dataclass

# `extern`/`implemented_by` are only the forbidden FFI/override escape hatches when they appear as the
# `@[extern ...]` / `@[implemented_by ...]` attribute or the `attribute [...] identifier` command form.
# The pattern matches either introducer form: `@[...]` or `attribute [...`, e.g.
# `(?:@|\battribute\s*)\[[^\]]*\bextern\b` for extern.
# `initialize`/`builtin_initialize` are top-level commands and only mean anything as the leading token
# of a line; `x.initialize` (a field/dot access) is not the command.
# `Environment.add` needs a leading word boundary too, so a fused identifier like `FooEnvironment.add`
# (not the `Lean.Environment.add` API) does not fire.
PATTERNS = [
    (re.compile(r"\bsorry(Ax)?\b"), "axioms", "`sorry`/`sorryAx` is not allowed"),
    (re.compile(r"\badmit\b"), "axioms", "`admit` is not allowed"),
    (re.compile(r"skipKernelTC"), "checker", "`debug.skipKernelTC` is not allowed"),
    (re.compile(r"\bEnvironment\.add\b"), "checker", "`Environment.add` is not allowed"),
    (re.compile(r"\bunsafe\b"), "payload", "`unsafe` is not allowed"),
    (re.compile(r"(?:@|\battribute\s*)\[[^\]]*\bimplemented_by\b"), "payload", "`implemented_by` is not allowed"),
    (re.compile(r"(?:@|\battribute\s*)\[[^\]]*\bextern\b"), "payload", "`extern` is not allowed"),
    (re.compile(r"^\s*(builtin_)?initialize\b"), "payload", "`initialize` is not allowed"),
    (re.compile(r"\bIO\.Process\b"), "payload", "`IO.Process` is not allowed"),
    # Pretty-printer extensions could make the readable statement shown to reviewers misleading. kogaion_check imports
    # without loading environment extensions, so they never run there; this only gives an early, clear message.
    (re.compile(r"(?:@|\battribute\s*)\[[^\]]*\b(?:app_unexpander|app_delab|delab)\b"), "checker",
     "pretty-printer extensions are not allowed in submissions (`app_unexpander`/`delab`)"),
    (re.compile(r"\bpp_using\b"), "checker", "pretty-printer extensions are not allowed in submissions (`pp_using`)"),
]


@dataclass(frozen=True)
class Finding:
    path: str
    line: int
    cls: str
    msg: str


def strip_comments(src: str) -> str:
    """Remove `-- ...` line comments and nested `/- ... -/` block comments (including the `/-- -/`
    and `/-! -/` doc-comment spellings, which are just block comments with extra punctuation right
    after the opener). Every newline is preserved so line numbers in the result still match src."""
    out, i, n, depth = [], 0, len(src), 0
    while i < n:
        two = src[i:i + 2]
        if depth == 0 and two == "--":
            j = src.find("\n", i)
            i = n if j < 0 else j
            continue
        if two == "/-":
            depth += 1
            i += 2
            continue
        if depth and two == "-/":
            depth -= 1
            i += 2
            continue
        if depth == 0:
            out.append(src[i])
        elif src[i] == "\n":
            out.append("\n")
        i += 1
    return "".join(out)


def scan(files: dict[str, str]) -> list[Finding]:
    found = []
    for path in sorted(files):
        for ln, line in enumerate(strip_comments(files[path]).split("\n"), 1):
            for rx, cls, msg in PATTERNS:
                if rx.search(line):
                    found.append(Finding(path, ln, cls, f"{msg} ({path}:{ln})"))
                    break
    return found
