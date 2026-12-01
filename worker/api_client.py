"""Thin client for the worker endpoints of the shared-ledger API. Standard library only."""
import json, urllib.error, urllib.request

def urllib_transport(method, url, body, headers, timeout=120):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            raw = r.read()
            return r.status, (json.loads(raw) if raw else None)
    except urllib.error.HTTPError as e:
        raw = e.read()
        try:
            return e.code, (json.loads(raw) if raw else None)
        except ValueError:
            return e.code, {"error": "non_json", "detail": raw[:200].decode(errors="replace"), "retry": False}
    except (urllib.error.URLError, TimeoutError, OSError) as e:
        return 0, {"error": "network", "detail": str(e), "retry": True}

class ApiUnavailable(Exception):
    pass

class ApiClient:
    def __init__(self, api_url: str, key: str, transport=urllib_transport):
        self.api_url, self.key, self.transport = api_url.rstrip("/"), key, transport

    def _call(self, method, path, body=None):
        headers = {"Authorization": f"Bearer {self.key}", "Content-Type": "application/json", "User-Agent": "kogaion-worker"}
        return self.transport(method, f"{self.api_url}/{path}", body, headers)

    def get(self, path):
        return self._call("GET", path)

    def lease(self):
        st, j = self._call("POST", "worker/lease")
        if st == 204:
            return None
        if st == 200 and isinstance(j, dict):
            return j
        raise ApiUnavailable(f"lease: {st} {j}")

    def heartbeat(self, lean: str, mathlib_rev: str) -> bool:
        st, _ = self._call("POST", "worker/heartbeat", {"lean": lean, "mathlib_rev": mathlib_rev})
        return st == 200

    def verdict(self, submission_id, lease_token, build_verdict, toolchain, checked_statement, axioms, log):
        return self._call("POST", "worker/verdict", {"id": submission_id, "lease_token": lease_token, "build_verdict": build_verdict,
                                                     "toolchain": toolchain, "checked_statement": checked_statement,
                                                     "axioms": list(axioms), "log": log})
