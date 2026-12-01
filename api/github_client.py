"""Minimal GitHub REST v3 client over urllib with an injectable transport. Standard library only, so
scripts/archive_merge.py can import it in CI without the API venv."""
import base64, json, urllib.error, urllib.parse, urllib.request

API = "https://api.github.com"

def urllib_transport(method, url, body, headers):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            raw = r.read()
            return r.status, (json.loads(raw) if raw else None)
    except urllib.error.HTTPError as e:
        raw = e.read()
        try:
            return e.code, (json.loads(raw) if raw else None)
        except ValueError:
            return e.code, {"message": raw[:300].decode(errors="replace")}

class GitHubError(Exception):
    def __init__(self, status, detail):
        super().__init__(f"GitHub {status}: {detail}")
        self.status = status

class GitHubClient:
    def __init__(self, repo: str, token, transport=urllib_transport, api: str = API):
        self.repo, self._token, self.transport, self.api = repo, token, transport, api

    def __repr__(self):   # never show the token
        return f"GitHubClient(repo={self.repo!r})"

    def _headers(self):
        tok = self._token() if callable(self._token) else self._token
        return {"Authorization": f"Bearer {tok}", "Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28",
                "User-Agent": "kogaion-archive-bot", "Content-Type": "application/json"}

    def call(self, method, path, body=None, ok=(200, 201, 202, 204)):
        url = path if path.startswith("http") else f"{self.api}{path}"
        st, j = self.transport(method, url, body, self._headers())
        if st not in ok:
            raise GitHubError(st, j.get("message", j) if isinstance(j, dict) else j)
        return j

    def _r(self, path):
        return f"/repos/{self.repo}{path}"

    def branch_sha(self, branch):
        return self.call("GET", self._r(f"/git/ref/heads/{branch}"))["object"]["sha"]

    def commit_tree(self, commit_sha):
        return self.call("GET", self._r(f"/git/commits/{commit_sha}"))["tree"]["sha"]

    def get_file(self, path, ref):
        try:
            j = self.call("GET", self._r(f"/contents/{path}?ref={ref}"))
        except GitHubError as e:
            if e.status == 404:
                return None
            raise
        if j.get("encoding") == "base64" and j.get("content"):
            return base64.b64decode(j["content"])
        blob = self.call("GET", self._r(f"/git/blobs/{j['sha']}"))   # files over 1 MB come back without content
        return base64.b64decode(blob["content"])

    def create_blob(self, data: bytes):
        return self.call("POST", self._r("/git/blobs"), {"content": base64.b64encode(data).decode(), "encoding": "base64"})["sha"]

    def create_tree(self, base_tree, entries):
        return self.call("POST", self._r("/git/trees"), {"base_tree": base_tree, "tree": entries})["sha"]

    def create_commit(self, message, tree, parent):
        return self.call("POST", self._r("/git/commits"), {"message": message, "tree": tree, "parents": [parent]})["sha"]

    def create_branch(self, name, sha):
        return self.call("POST", self._r("/git/refs"), {"ref": f"refs/heads/{name}", "sha": sha})

    def update_ref(self, name, sha, force=True):
        return self.call("PATCH", self._r(f"/git/refs/heads/{name}"), {"sha": sha, "force": force})

    def create_pull(self, title, head, base, body):
        return self.call("POST", self._r("/pulls"), {"title": title, "head": head, "base": base, "body": body})

    def add_labels(self, number, labels):
        return self.call("POST", self._r(f"/issues/{number}/labels"), {"labels": labels})

    def list_pulls(self, state="open", head=None):
        q = f"state={state}&per_page=100" + (f"&head={urllib.parse.quote(head, safe='')}" if head else "")
        return self.call("GET", self._r(f"/pulls?{q}"))

    def get_pull(self, number):
        return self.call("GET", self._r(f"/pulls/{number}"))

    def check_runs(self, sha):
        return self.call("GET", self._r(f"/commits/{sha}/check-runs?per_page=100"))

    def merge_pull(self, number, method="squash", sha=None):
        body = {"merge_method": method}
        if sha:
            body["sha"] = sha
        return self.call("PUT", self._r(f"/pulls/{number}/merge"), body)
