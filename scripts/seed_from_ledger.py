#!/usr/bin/env python3
"""Seed a shared ledger from a local ledger.jsonl using a maintainer key. Standard library only.

    scripts/seed_from_ledger.py --ledger ledger.jsonl --api URL [--key MAINTAINER_KEY | env KOGAION_MAINTAINER_KEY] [--aliases PATH] [--dry-run]

Every record whose status is not CANDIDATE/SKIPPED/REJECTED/POLICY becomes a shared problem (POST /problems with
confirm_new=true, matched by source_key when one can be derived) plus the maintainer's assessment (POST /assessments).
The owner lab's slug -> problem id map is merged into .kogaion/aliases.json; slugs already there are re-linked with\npick=<id> rather than created again, so re-seeding is idempotent even without a source_key. --dry-run prints and sends/writes nothing.
"""
import argparse, importlib.util, json, os, sys, urllib.request, urllib.error
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]  # the directory containing ORCHESTRATOR.md

def _load_client():
    """Reuse the lab client's derive_source_key without putting scripts/ on this process's sys.path."""
    if "kogaion_sync" in sys.modules:
        return sys.modules["kogaion_sync"]
    spec = importlib.util.spec_from_file_location("kogaion_sync", ROOT / "scripts" / "kogaion_sync.py")
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return mod

_client = _load_client()
derive_source_key = _client.derive_source_key
SKIP = _client.NEVER  # {CANDIDATE, SKIPPED, REJECTED, POLICY}: not seeded

def _post(api, key, path, body):
    req = urllib.request.Request(f"{api.rstrip('/')}/{path}", data=json.dumps(body).encode(), method="POST",
                                 headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r: return r.status, json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        txt = e.read()
        try: return e.code, json.loads(txt or b"{}")
        except json.JSONDecodeError: return e.code, {"error": "http", "detail": txt[:200].decode(errors="replace")}
    except (urllib.error.URLError, TimeoutError, OSError) as e:
        return 0, {"error": "network", "detail": str(e)}

def lit_verdict(rec):
    s = rec.get("status")
    if s in _client.NEGATIVE: return _client.NEGATIVE[s]
    lv = (rec.get("lit_verdict") or "").strip().split()
    w = lv[0].lower().strip("(),:;.")[:40] if lv else ""
    return w or None

def load_ledger(path):
    """Same merge rule as scripts/ledger.py load(): later lines update earlier fields of the same slug."""
    recs = {}
    for line in Path(path).read_text().splitlines():
        if line.strip():
            r = json.loads(line); recs.setdefault(r["slug"], {}).update(r)
    return recs

def problem_body(slug, r):
    sr = r.get("scout_record") or {}
    return {"statement_verbatim": sr.get("statement") or "(statement missing)",
            "source_citation": sr.get("source") or sr.get("source_type") or "(source missing)",
            "source_key": derive_source_key(r), "title": r.get("title") or slug, "local_slug": slug, "confirm_new": True}

def assessment_body(pid, r):
    sr = r.get("scout_record") or {}
    return {"problem_id": pid, "N": float(r.get("N") or 1), "T": float(r.get("T") or 0),
            "lit_verdict": lit_verdict(r), "local_status": r["status"],
            # a negative verdict needs a citation; the maintainer's own record may name nothing better than the source
            "citation": _client.citation_of(r) or _client.references(str(sr.get("source"))) or str(sr.get("source") or sr.get("source_type") or r["slug"])[:500]}

def main(argv=None):
    ap = argparse.ArgumentParser(prog="scripts/seed_from_ledger.py")
    ap.add_argument("--ledger", default=str(ROOT / "ledger.jsonl")); ap.add_argument("--api", required=True)
    ap.add_argument("--key", default=os.environ.get("KOGAION_MAINTAINER_KEY"),
                    help="maintainer key (default: $KOGAION_MAINTAINER_KEY; prefer the env var, argv is visible in ps)"); ap.add_argument("--aliases", default=str(ROOT / ".kogaion" / "aliases.json"))
    ap.add_argument("--dry-run", action="store_true", help="print what would be posted; send and write nothing")
    a = ap.parse_args(argv)
    if not a.key: ap.error("--key is required (or set KOGAION_MAINTAINER_KEY)")
    ap_ = Path(a.aliases)
    try: known = json.loads(ap_.read_text())
    except (FileNotFoundError, json.JSONDecodeError): known = {}
    aliases, rows, failed = {}, [], 0
    for slug, r in load_ledger(a.ledger).items():
        if not r.get("status") or r["status"] in SKIP: continue
        body = problem_body(slug, r)
        if a.dry_run:
            ab = assessment_body("<new>", r)
            rows.append((slug, r["status"], body["source_key"] or "-", "would create", f"N={ab['N']:g} T={ab['T']:g} lit={ab['lit_verdict']}"))
            continue
        if known.get(slug):  # already seeded: re-link instead of creating a second copy (matters when source_key is None)
            body = {**body, "pick": known[slug], "confirm_new": False}
        st, j = _post(a.api, a.key, "problems", body)
        if st not in (200, 201):
            failed += 1; rows.append((slug, r["status"], body["source_key"] or "-", f"FAILED {st} {j.get('error')}", "-")); continue
        pid = j["problem_id"]; aliases[slug] = pid
        st2, j2 = _post(a.api, a.key, "assessments", assessment_body(pid, r))
        if st2 != 200: failed += 1
        rows.append((slug, r["status"], body["source_key"] or "-", "created" if j.get("created") else "existing",
                     "assessed" if st2 == 200 else f"assess FAILED {st2} {j2.get('error')}"))
    head = ("slug", "status", "source_key", "problem", "assessment")
    widths = [max(len(str(x[i])) for x in (head, *rows)) for i in range(len(head))]
    for row in (head, *rows):
        print("  ".join(str(x).ljust(w) for x, w in zip(row, widths)).rstrip())
    if a.dry_run:
        print(f"dry run: {len(rows)} problem(s) would be posted; nothing sent, nothing written")
        return 0
    p = ap_; merged = {**known, **aliases}
    p.parent.mkdir(parents=True, exist_ok=True); p.write_text(json.dumps(merged, indent=1))
    print(f"{len(aliases)} alias(es) written to {p}; {failed} failure(s)")
    return 1 if failed else 0

if __name__ == "__main__":
    sys.exit(main())
