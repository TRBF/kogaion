#!/usr/bin/env python3
"""kogaion shared-ledger client. Standard library only. No-op without .kogaion/lab.toml."""
import argparse, json, os, sys, tomllib, urllib.error, urllib.request, uuid
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = ROOT / ".kogaion" / "lab.toml"
OUTBOX = ROOT / ".kogaion" / "outbox.jsonl"
REJECTED = ROOT / ".kogaion" / "outbox.rejected.jsonl"
SHARED = ROOT / ".kogaion" / "shared.json"
NO_CONFIG_MSG = "shared ledger: no .kogaion/lab.toml, nothing to do (run `scripts/ledger.py register --api URL --name NAME --accept-licence`)"

def _urllib_transport(method, url, body, headers, raw):
    data = raw if raw is not None else (json.dumps(body).encode() if body is not None else None)
    req = urllib.request.Request(url, data=data, method=method, headers=headers or {})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            txt = r.read().decode() or "{}"
            return r.status, (json.loads(txt) if txt.strip() else {})
    except urllib.error.HTTPError as e:
        txt = e.read().decode() or "{}"
        try: return e.code, json.loads(txt)
        except json.JSONDecodeError: return e.code, {"error": "http", "detail": txt[:200], "retry": e.code >= 500}
    except (urllib.error.URLError, TimeoutError, OSError) as e:
        return 0, {"error": "network", "detail": str(e), "retry": True}

TRANSPORT = _urllib_transport

def load_config():
    if not CONFIG_PATH.exists():
        return None
    cfg = tomllib.loads(CONFIG_PATH.read_text())
    if not cfg.get("api_url") or not cfg.get("lab_key"):
        return None
    return cfg

def request(method, path, body=None, headers=None, raw=None, cfg=None):
    cfg = cfg or load_config()
    h = {"Authorization": f"Bearer {cfg['lab_key']}", **(headers or {})} if cfg else dict(headers or {})
    if raw is None and body is not None:
        h.setdefault("Content-Type", "application/json")
    base = (cfg["api_url"] if cfg else "").rstrip("/")
    return TRANSPORT(method, f"{base}/{path.lstrip('/')}", body, h, raw)

def _write_config(api_url, lab_key, lab_id):
    CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
    CONFIG_PATH.write_text(f'api_url = {json.dumps(api_url)}\nlab_key = {json.dumps(lab_key)}\nlab_id = {json.dumps(lab_id)}\n')
    os.chmod(CONFIG_PATH, 0o600)

def cmd_register(api_url, name, accept):
    if not accept:
        print("register: you must pass --accept-licence (results you submit are published under the repo licence)")
        return 2
    status, j = TRANSPORT("POST", f"{api_url.rstrip('/')}/labs", {"name": name, "accept_licence": True}, {"Content-Type": "application/json"}, None)
    if status != 201:
        print(f"register failed: {status} {j}")
        return 1
    _write_config(api_url, j["key"], j["lab_id"])
    print(f"registered lab {j['lab_id']}\nkey (shown once, saved to {CONFIG_PATH.relative_to(ROOT)}): {j['key']}")
    return 0

def pull_shared(cfg):
    status, j = request("GET", "problems", cfg=cfg)
    if status != 200:
        return None, (status, j)
    j["fetched_at"] = datetime.now(timezone.utc).isoformat()
    SHARED.parent.mkdir(parents=True, exist_ok=True)
    SHARED.write_text(json.dumps(j, indent=1))
    return j, None

def cmd_status_shared():
    cfg = load_config()
    if not cfg:
        print(NO_CONFIG_MSG); return 0
    j, err = pull_shared(cfg)
    if err:
        print(f"status-shared: cannot reach the service: {err}"); return 1
    print(f"{'status':<20} {'claims':>6}  {'N':>3} {'T':>4}  title")
    for p in j["problems"]:
        a = p.get("assessment") or {}
        print(f"{p['status']:<20} {p.get('live_claims',0):>6}  {str(a.get('N','')):>3} {str(a.get('T','')):>4}  {p['title']}")
    return 0

def _stub(name):
    """No-config no-op rule: without .kogaion/lab.toml every new command prints one line and exits 0."""
    if not load_config():
        print(NO_CONFIG_MSG); return 0
    print(f"{name}: not implemented yet"); return 0

def main(argv):
    ap = argparse.ArgumentParser(prog="ledger.py")
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("register"); r.add_argument("--api", required=True); r.add_argument("--name", required=True); r.add_argument("--accept-licence", action="store_true")
    sub.add_parser("sync").add_argument("--pick", action="append", default=[])
    sub.add_parser("status-shared")
    sub.add_parser("submit").add_argument("args", nargs=argparse.REMAINDER)
    sub.add_parser("review").add_argument("args", nargs=argparse.REMAINDER)
    args = ap.parse_args(argv)
    if args.cmd == "register":
        return cmd_register(args.api, args.name, args.accept_licence)
    if args.cmd == "status-shared":
        return cmd_status_shared()
    if args.cmd in ("sync", "submit", "review"):
        return _stub(args.cmd)
    return 2

import re
NEVER = {"CANDIDATE", "SKIPPED", "REJECTED", "POLICY"}
_PATTERNS = [
    (re.compile(r"Kourovka\s+(\d+\.\d+)", re.I), "kourovka:{0}"),
    (re.compile(r"erdosproblems\.com\s*#?\s*(\d+)", re.I), "erdos:{0}"),
    (re.compile(r"OEIS\s+(A\d{6})", re.I), "oeis:{0}"),
    (re.compile(r"\bMO\s+(?:question\s+)?(\d+)", re.I), "mo:{0}"),
]
_ARXIV = re.compile(r"arXiv:?\s*(\d{4}\.\d{4,5})", re.I)
_LABEL = re.compile(r"(?:Open\s+Question|Problem|Conjecture|Question)\s+([A-Za-z]?\d+(?:\.\d+)*)", re.I)

def derive_source_key(rec):
    sr = rec.get("scout_record") or {}
    text = " ".join(str(sr.get(k, "")) for k in ("source_type", "source"))
    for pat, fmt in _PATTERNS:
        m = pat.search(text)
        if m: return fmt.format(m.group(1))
    m = _ARXIV.search(text)
    if m:
        lab = _LABEL.search(text)
        if lab:
            kind = lab.group(0).split()[0].lower()
            tag = {"open": "OQ", "problem": "P", "conjecture": "C", "question": "Q"}.get(kind, "")
            return f"arxiv:{m.group(1)}#{tag}{lab.group(1)}"
        return f"arxiv:{m.group(1)}"
    return None

def _append(intents):
    if not intents: return intents
    OUTBOX.parent.mkdir(parents=True, exist_ok=True)
    with OUTBOX.open("a") as f:
        for it in intents:
            f.write(json.dumps(it) + "\n")
    return intents

def _assess_intent(rec):
    sr = rec.get("scout_record") or {}
    return {"op": "assess", "id": str(uuid.uuid4()), "slug": rec["slug"], "title": rec.get("title") or rec["slug"],
            "statement": sr.get("statement", ""), "source": sr.get("source") or sr.get("source_type", ""),
            "source_url": None, "source_key": derive_source_key(rec), "N": rec.get("N"), "T": rec.get("T"),
            "lit_verdict": rec.get("lit_verdict"), "local_status": rec["status"]}

def record_transition(prev, new):
    ps, ns = (prev or {}).get("status"), new.get("status")
    if ns in NEVER or ns is None:
        return []
    out = []
    rank = ["OPEN", "IN_PROGRESS", "STALLED", "UNVERIFIED", "PARTIAL", "SOLVED_INFORMAL", "SOLVED_FORMAL", "KNOWN_RESULT", "ALREADY_SOLVED", "AMBIGUOUS"]
    became = ps != ns
    if ns == "OPEN" and new.get("lit_verdict") and (became or any((prev or {}).get(k) != new.get(k) for k in ("N", "T", "lit_verdict"))):
        out.append(_assess_intent(new))
    if ns == "IN_PROGRESS" and became:
        if ps != "OPEN" or not (prev or {}).get("lit_verdict"):
            out.append(_assess_intent(new))
        out.append({"op": "claim", "id": str(uuid.uuid4()), "slug": new["slug"]})
    if ns == "IN_PROGRESS" and not became and new.get("note"):
        out.append({"op": "event", "id": str(uuid.uuid4()), "slug": new["slug"], "kind": "round_done",
                    "text": str(new["note"])[:4000], "payload": {"note": True}})
    if ns == "STALLED" and became:
        out.append({"op": "event", "id": str(uuid.uuid4()), "slug": new["slug"], "kind": "stalled", "text": str(new.get("note") or "stalled")[:4000]})
        out.append({"op": "release", "id": str(uuid.uuid4()), "slug": new["slug"]})
    if ns in rank[3:] and became and (ROOT / "problems" / new["slug"] / "lean").is_dir():
        print(f"shared ledger: {new['slug']} is {ns} with a lean/ directory; run `scripts/ledger.py submit {new['slug']}` to send it for verification")
    return _append(out)

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
