#!/usr/bin/env python3
"""Daily health probe for the shared ledger. Standard library only. Exit 1 means "open an issue".

Failure = /health unreachable (including any non-2xx answer), db != ok, jobs waiting (queue_depth > 0) while the
worker has not been seen for 15 minutes, or the oldest queued job older than 24 hours. A sleeping worker with an
empty queue is fine: the worker host may be off when idle. Env: KOGAION_API_URL (default https://api.kogaion-lab.com).
"""
import json, os, sys, urllib.request

WORKER_STALE_S = 15 * 60
QUEUE_STALE_S = 24 * 3600

def main():
    api = os.environ.get("KOGAION_API_URL", "https://api.kogaion-lab.com")
    try:
        with urllib.request.urlopen(f"{api.rstrip('/')}/health", timeout=30) as r:
            h = json.load(r)
        if not isinstance(h, dict):
            raise ValueError(f"unexpected body {h!r}")
    except Exception as e:  # any failure to reach or parse is a failure to report
        print(f"health: unreachable: {e}")
        return 1
    bad = []
    if h.get("db") != "ok":
        bad.append(f"db={h.get('db')}")
    seen, depth = h.get("worker_last_seen_s"), h.get("queue_depth") or 0
    if depth > 0 and (seen is None or seen > WORKER_STALE_S):
        bad.append(f"queue_depth={depth} but worker_last_seen_s={seen}")
    oldest = h.get("oldest_queued_age_s") or 0
    if oldest > QUEUE_STALE_S:
        bad.append(f"oldest_queued_age_s={oldest}")
    print("health:", json.dumps(h), ("FAIL: " + "; ".join(bad)) if bad else "OK")
    return 1 if bad else 0

if __name__ == "__main__":
    sys.exit(main())
