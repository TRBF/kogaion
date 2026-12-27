#!/usr/bin/env python3
"""Write site/data/shared.json and site/data/leaderboard.json from the shared ledger. Standard library only.

Usage: shared_snapshot.py [--api URL] [--key KEY] [--out PATH] [--out-leaderboard PATH]
Env:   KOGAION_API_URL (default https://api.kogaion-lab.com), KOGAION_SNAPSHOT_KEY (an ordinary lab key such as
       `snapshot-bot`, never the maintainer key; it only reads). Flags override the environment.

Prints "changed" or "unchanged" and exits 0 on success. Exits 1 if the problems/submissions fetch fails, leaving
both files untouched. If only the leaderboard fetch fails (e.g. the API is deployed but /leaderboard is not live
yet), site/data/shared.json is still refreshed and site/data/leaderboard.json keeps its previous content; a
"leaderboard failed, previous file kept: <e>" message goes to stderr and the process still exits 1.
"unchanged" compares everything except fetched_at, so the Action commits only when the board moved; fetched_at is
still refreshed (and committed) every REFRESH_HOURS so a healthy but quiet board never looks stale on the site.
The leaderboard (GET /leaderboard, public) is stored as the API returns it; "changed" is printed when either file moved.
The file is written atomically (temp file in the same directory, then os.replace).
"""
import argparse, http.client, json, os, sys, tempfile, time, urllib.error, urllib.request
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "site", "data", "shared.json")
OUT_LEADERBOARD = os.path.join(ROOT, "site", "data", "leaderboard.json")
DEFAULT_API = "https://api.kogaion-lab.com"
REFRESH_HOURS = 12
RETRY_DELAYS = (2, 5, 15)   # seconds; the API's platform answers 503 for a moment while it replaces an instance
SLEEP = time.sleep          # injectable so tests never wait

def get(api, key, path):
    """GET one endpoint; a 5xx or a network failure is retried after each of RETRY_DELAYS, a 4xx is not."""
    for delay in (*RETRY_DELAYS, None):
        try:
            return _get_once(api, key, path)
        except (urllib.error.URLError, TimeoutError, ConnectionError, http.client.HTTPException) as e:
            if delay is None or (isinstance(e, urllib.error.HTTPError) and e.code < 500):
                raise
            print(f"{path}: {e}; retrying in {delay} s", file=sys.stderr)
            SLEEP(delay)

def _get_once(api, key, path):
    req = urllib.request.Request(f"{api.rstrip('/')}/{path}",
                                 headers={"Authorization": f"Bearer {key}", "Accept": "application/json", "User-Agent": "kogaion-snapshot"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)

def flags(acc):
    # the shared ledger v1 rejects native_decide outright, so there is no axiom flag (no ofReduceBool) to carry
    return ["independent_reproof"] if acc.get("novelty") == "independent_reproof" else []

def verdict_counts(verdicts):
    """Labs per negative lit-check verdict; the citations and lab tags stay off the public board."""
    out = {}
    for v in verdicts or []:
        out[v["verdict"]] = out.get(v["verdict"], 0) + 1
    return out

def build(problems, submissions, fetched_at):
    probs = []
    for p in problems.get("problems", []):
        acc = p.get("accepted")
        probs.append({"id": p["id"], "slug": p.get("canonical_slug"), "title": p.get("title"), "source_key": p.get("source_key"),
                      "source_url": p.get("source_url"), "status": p["status"], "live_claims": p.get("live_claims", 0),
                      "claims": p.get("claims", []), "assessment": p.get("assessment"), "verdicts": verdict_counts(p.get("verdicts")),
                      "accepted": None if not acc else {"lab": acc.get("lab"), "summary": acc.get("summary"), "novelty": acc.get("novelty"),
                                                        "fidelity": acc.get("fidelity"), "flags": flags(acc)}})
    # submitter prose (summary) is deliberately not copied: the "not yet reviewed" section shows structured fields only
    subs = [{"id": s["id"], "problem_id": s["problem_id"], "lab": s["lab"], "kind": s["kind"], "claimed_status": s["claimed_status"],
             "created_at": s["created_at"], "accepted_at": s.get("accepted_at"),
             "gates": {"build": s.get("build_verdict"), "fidelity": s.get("fidelity_verdict"), "novelty": s.get("novelty_verdict")},
             "worker_state": s.get("worker_state"), "archive_pr": s.get("archive_pr")}
            for s in submissions.get("submissions", [])]
    probs.sort(key=lambda p: (p["slug"] or "", p["id"]))
    subs.sort(key=lambda s: s["created_at"], reverse=True)
    return {"fetched_at": fetched_at, "problems": probs, "submissions": subs}

def _strip(doc):
    return {k: v for k, v in doc.items() if k != "fetched_at"}

def _age_hours(iso):
    try:
        return (datetime.now(timezone.utc) - datetime.fromisoformat(iso)).total_seconds() / 3600
    except (TypeError, ValueError):
        return float("inf")

def _read(path):
    try:
        with open(path) as f:
            return json.load(f)
    except (OSError, json.JSONDecodeError):
        return None

def _write_atomic(path, doc):
    d = os.path.dirname(os.path.abspath(path))
    fd, tmp = tempfile.mkstemp(prefix=".shared-", suffix=".json.tmp", dir=d)
    try:
        with os.fdopen(fd, "w") as f:
            json.dump(doc, f, ensure_ascii=False, indent=0); f.write("\n")
        os.chmod(tmp, 0o644)
        os.replace(tmp, path)
    except BaseException:
        if os.path.exists(tmp): os.unlink(tmp)
        raise

def _leaderboard(doc, fetched_at):
    """The API's leaderboard, verbatim except fetched_at (set here so both files share one timestamp)."""
    if not isinstance(doc, dict) or not isinstance(doc.get("users"), list):
        raise ValueError("leaderboard: unexpected shape")
    return {"fetched_at": fetched_at, "skipped": int(doc.get("skipped") or 0), "users": doc["users"]}

def _refresh(path, new):
    """Write `new` unless the previous file matches it (ignoring fetched_at) and is younger than REFRESH_HOURS. Returns True when written."""
    old = _read(path)
    if isinstance(old, dict) and _strip(old) == _strip(new) and _age_hours(old.get("fetched_at")) < REFRESH_HOURS:
        return False
    _write_atomic(path, new)
    return True

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--api", default=None, help="API base URL (default: $KOGAION_API_URL or %s)" % DEFAULT_API)
    ap.add_argument("--key", default=None, help="lab key (default: $KOGAION_SNAPSHOT_KEY)")
    ap.add_argument("--out", default=None, help="output file (default: site/data/shared.json)")
    ap.add_argument("--out-leaderboard", default=None, dest="out_leaderboard", help="leaderboard output file (default: site/data/leaderboard.json)")
    a = ap.parse_args([] if argv is None else argv)
    api = a.api or os.environ.get("KOGAION_API_URL") or DEFAULT_API
    key = a.key or os.environ.get("KOGAION_SNAPSHOT_KEY")
    out = a.out or OUT
    if not key:
        sys.exit("KOGAION_SNAPSHOT_KEY not set")
    out_lb = a.out_leaderboard or OUT_LEADERBOARD
    exc = (urllib.error.URLError, TimeoutError, OSError, ValueError, KeyError, TypeError, AttributeError, http.client.HTTPException)
    fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    try:
        problems, submissions = get(api, key, "problems"), get(api, key, "submissions")
        new = build(problems, submissions, fetched_at)
    except exc as e:
        sys.exit(f"snapshot failed, previous files kept: {e}")
    try:
        lb = _leaderboard(get(api, key, "leaderboard"), fetched_at)
    except exc as e:
        print(f"leaderboard failed, previous file kept: {e}", file=sys.stderr)
        _refresh(out, new)
        sys.exit(1)
    changed = _refresh(out, new)
    changed = _refresh(out_lb, lb) or changed
    print("changed" if changed else "unchanged"); return 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
