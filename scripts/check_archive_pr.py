#!/usr/bin/env python3
"""CI check for archive-bot pull requests (branches bot/*): the diff against the base must be exactly what the bot may write.
That is: additions only, all under one `problems/<slug>/`; every file under `problems/<slug>/submissions/<id6>/` for a
single `<id6>` equal to the first 6 hex characters of the appended ledger line's `submission_id`, except the top-level
`statement.md`, `writeup.tex` and `verification-shared.md` (added only when absent on main); allowlisted extensions, no
symlinks or executables, the size cap; and `ledger.jsonl` modified by appending exactly one line.
Usage: scripts/check_archive_pr.py --base <ref> [--head HEAD] [--repo DIR]. Exit 1 with one ERROR line per violation.
Standard library only; the shape constants are a copy of the archive bot's (functions/api/archive.ts)."""
import argparse, json, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# The archive bot's shape constants (functions/api/archive.ts); tests/test_check_archive_pr.py keeps the two in step.
ARCHIVE_ALLOWLIST = {".md", ".tex", ".lean", ".py", ".sage", ".txt", ".json", ".csv", ".toml", ".bib", ".drat", ".cnf"}
ARCHIVE_MAX_BYTES = 2 * 1024 * 1024
SLUG_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
SUBMISSIONS_DIR = "submissions"
TOP_LEVEL_FILES = ("statement.md", "writeup.tex", "verification-shared.md")

def id6(sid) -> str:
    return str(sid).replace("-", "")[:6]

ID6_RE = re.compile(r"^[0-9a-f]{6}$")

def _git(repo, *args, binary=False):
    p = subprocess.run(["git", "-C", repo, *args], check=True, capture_output=True)
    return p.stdout if binary else p.stdout.decode()

def changed(repo, base, head):
    parts = _git(repo, "diff", "--name-status", "--no-renames", "-z", f"{base}...{head}").split("\0")
    pairs, i = [], 0
    while i + 1 < len(parts):
        if parts[i] == "":
            i += 1; continue
        pairs.append((parts[i], parts[i + 1])); i += 2
    return pairs

def _mode(repo, head, path):
    out = _git(repo, "ls-tree", head, "--", path)
    return out.split(" ")[0] if out else ""

def check(repo, base, head):
    errors, slugs, dirs, total = [], set(), set(), 0
    pairs = changed(repo, base, head)
    if not pairs:
        return ["empty diff"]
    for status, path in pairs:
        if path == "ledger.jsonl":
            if status != "M":
                errors.append(f"ledger.jsonl must be modified by appending, got {status}")
            continue
        m = re.match(r"^problems/([^/]+)/(.+)$", path)
        if not m:
            errors.append(f"path outside problems/<slug>/: {path}"); continue
        slug = m.group(1)
        if not SLUG_RE.match(slug):
            errors.append(f"bad slug in path: {path}"); continue
        slugs.add(slug)
        if status != "A":
            errors.append(f"only additions are allowed under problems/, got {status} {path}"); continue
        rest = m.group(2)
        sm = re.match(rf"^{SUBMISSIONS_DIR}/([^/]+)/.+$", rest)
        if sm:
            if not ID6_RE.match(sm.group(1)):
                errors.append(f"bad submission directory: {path}"); continue
            dirs.add(sm.group(1))
        elif rest not in TOP_LEVEL_FILES:
            errors.append(f"not under problems/{slug}/{SUBMISSIONS_DIR}/<id6>/: {path}"); continue
        if not any(path.endswith(ext) for ext in ARCHIVE_ALLOWLIST):
            errors.append(f"extension not in allowlist: {path}"); continue
        mode = _mode(repo, head, path)
        if mode == "120000":
            errors.append(f"symlink: {path}"); continue
        if mode == "100755":
            errors.append(f"executable bit: {path}"); continue
        total += int(_git(repo, "cat-file", "-s", f"{head}:{path}").strip())
    if not dirs:
        errors.append(f"archive PR must add files under problems/<slug>/{SUBMISSIONS_DIR}/<id6>/")
    if len(slugs) > 1:
        errors.append(f"more than one problem slug touched: {sorted(slugs)}")
    if len(dirs) > 1:
        errors.append(f"more than one submission directory: {sorted(dirs)}")
    if total > ARCHIVE_MAX_BYTES:
        errors.append(f"added content {total} bytes exceeds {ARCHIVE_MAX_BYTES}")
    if not any(p == "ledger.jsonl" for _, p in pairs):
        errors.append("ledger.jsonl not appended")
        return errors
    try:
        old = _git(repo, "show", f"{base}:ledger.jsonl", binary=True)
    except subprocess.CalledProcessError:
        errors.append("ledger.jsonl: does not exist at base (nothing to append to)")
        return errors
    new = _git(repo, "show", f"{head}:ledger.jsonl", binary=True)
    if old and not old.endswith(b"\n"):
        old += b"\n"
    if not new.startswith(old):
        errors.append("ledger.jsonl: existing lines were edited or removed")
        return errors
    added = [l for l in new[len(old):].split(b"\n") if l.strip()]
    if len(added) != 1:
        errors.append(f"ledger.jsonl: exactly one line must be appended, got {len(added)}")
        return errors
    try:
        rec = json.loads(added[0])
    except ValueError as e:
        return errors + [f"ledger.jsonl: appended line is not JSON ({e})"]
    for k in ("slug", "status", "submission_id", "submitted_by"):
        if not rec.get(k):
            errors.append(f"ledger.jsonl: appended line lacks {k}")
    if slugs and rec.get("slug") not in slugs:
        errors.append(f"ledger.jsonl: slug {rec.get('slug')!r} does not match {sorted(slugs)}")
    if len(dirs) == 1 and rec.get("submission_id"):
        (d,) = dirs
        if d != id6(rec["submission_id"]):
            errors.append(f"{SUBMISSIONS_DIR}/{d}/ does not match submission_id {rec['submission_id']!r} in the ledger line")
    return errors

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--base", required=True); ap.add_argument("--head", default="HEAD"); ap.add_argument("--repo", default=ROOT)
    a = ap.parse_args(argv)
    errs = check(a.repo, a.base, a.head)
    for e in errs:
        print("ERROR", e)
    print(f"archive PR check: {len(errs)} error(s)")
    return 1 if errs else 0

if __name__ == "__main__":
    sys.exit(main())
