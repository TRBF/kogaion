#!/usr/bin/env python3
"""Lint ledger.jsonl and the problems/ folders it refers to. Exit 1 on any violation.

Rules (the honesty rules, mechanised):
- every line is JSON with a kebab-case slug and a status from ledger.ORDER
- status >= OPEN needs problems/<slug>/statement.md
- PARTIAL / SOLVED_* needs a verification*.md report, writeup.tex, result_summary, verification_level
- SOLVED_FORMAL needs a lean/ directory or a certificate (DRAT / 'certificate') named in verification_level
- no record may carry a status above what those files support
"""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import ledger  # noqa: E402

SLUG = re.compile(r"_?[a-z0-9]+(-[a-z0-9]+)*")  # leading underscore = meta record (e.g. _policy)
TRANSIENT = {"LITCHECK", "POLICY"}  # statuses that appear mid-pipeline or on meta records
RESULT = {"SOLVED_FORMAL", "SOLVED_INFORMAL", "PARTIAL"}
NEEDS_STATEMENT = RESULT | {"UNVERIFIED", "IN_PROGRESS", "OPEN", "STALLED", "REJECTED", "KNOWN_RESULT"}


def main(root=ROOT):
    errors = []
    path = os.path.join(root, "ledger.jsonl")
    for n, line in enumerate(open(path), 1):
        line = line.strip()
        if not line:
            continue
        try:
            r = json.loads(line)
        except json.JSONDecodeError as e:
            errors.append(f"line {n}: not JSON ({e})"); continue
        if not isinstance(r.get("slug"), str) or not SLUG.fullmatch(r["slug"]):
            errors.append(f"line {n}: bad slug {r.get('slug')!r}")
        if "status" in r and r["status"] not in ledger.ORDER and r["status"] not in TRANSIENT:
            errors.append(f"line {n}: unknown status {r['status']!r}")
    ledger.ROOT = root
    ledger.LEDGER = path
    for slug, r in ledger.load().items():
        st = r.get("status")
        pdir = os.path.join(root, "problems", slug)
        has = lambda f: os.path.exists(os.path.join(pdir, f))
        has_verification = os.path.isdir(pdir) and any(n.startswith("verification") and n.endswith(".md") for n in os.listdir(pdir))
        if st in NEEDS_STATEMENT and not has("statement.md"):
            errors.append(f"{slug}: status {st} but no problems/{slug}/statement.md")
        if st in RESULT:
            if not has_verification:
                errors.append(f"{slug}: status {st} but no problems/{slug}/verification*.md")
            if not has("writeup.tex"):
                errors.append(f"{slug}: status {st} but no problems/{slug}/writeup.tex")
            for k in ("result_summary", "verification_level"):
                if not r.get(k):
                    errors.append(f"{slug}: status {st} but ledger record has no {k}")
        if st == "SOLVED_FORMAL":
            v = (r.get("verification_level") or "").lower()
            if not (has("lean") or "drat" in v or "certificate" in v or "lean" in v):
                errors.append(f"{slug}: SOLVED_FORMAL needs a lean/ directory or a certificate named in verification_level")
    for e in errors:
        print("ERROR", e)
    print(f"ledger lint: {len(errors)} error(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else ROOT))
