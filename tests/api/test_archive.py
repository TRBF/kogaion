import base64, gzip, io, json, subprocess, tarfile
import pytest
from tests.api.test_claims_events import _problem
from tests.api.test_submissions import _manifest

pytest.importorskip("jwt")

def _tgz(files):
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w:gz") as t:
        for name, data in files.items():
            ti = tarfile.TarInfo(name); ti.size = len(data); t.addfile(ti, io.BytesIO(data))
    return buf.getvalue()

PAYLOAD = _tgz({"lean/Foo.lean": b"import Mathlib\ntheorem Foo.t : True := trivial\n", "writeup.tex": b"\\documentclass{article}",
                "verification.md": b"# v\n", "bin/evil.so": b"\x7fELF", "notes.exe": b"MZ"})

class FakeGitHub:
    """In-memory GitHub REST stand-in for exactly the calls the archive bot makes."""
    def __init__(self, files=None, fail_on=None):
        self.files = {"ledger.jsonl": b'{"slug": "old", "status": "OPEN"}\n', **(files or {})}
        self.blobs, self.trees, self.commits, self.refs, self.pulls, self.labels, self.calls, self.fail_on = {}, {}, {}, {"main": "base0"}, [], {}, [], fail_on
    def __call__(self, method, url, body, headers):
        self.calls.append((method, url, body)); path = url.split("api.github.com", 1)[1]
        assert headers["Authorization"].startswith("Bearer ") and headers["User-Agent"]
        if self.fail_on and self.fail_on in path: return 502, {"message": "boom"}
        if method == "GET" and "/git/ref/heads/main" in path: return 200, {"object": {"sha": self.refs["main"]}}
        if method == "GET" and "/git/commits/" in path: return 200, {"tree": {"sha": "tree0"}}
        if method == "GET" and "/contents/" in path:
            p = path.split("/contents/", 1)[1].split("?")[0]
            if p not in self.files: return 404, {"message": "Not Found"}
            return 200, {"encoding": "base64", "content": base64.b64encode(self.files[p]).decode(), "sha": "fsha"}
        if method == "POST" and path.endswith("/git/blobs"):
            sha = f"blob{len(self.blobs)}"; self.blobs[sha] = base64.b64decode(body["content"]); return 201, {"sha": sha}
        if method == "POST" and path.endswith("/git/trees"): self.trees["tree1"] = body; return 201, {"sha": "tree1"}
        if method == "POST" and path.endswith("/git/commits"): self.commits["c1"] = body; return 201, {"sha": "c1"}
        if method == "POST" and path.endswith("/git/refs"): self.refs[body["ref"]] = body["sha"]; return 201, {"ref": body["ref"]}
        if method == "POST" and path.endswith("/pulls"): self.pulls.append(body); return 201, {"number": 7, "html_url": "https://github.com/o/r/pull/7"}
        if method == "POST" and "/issues/7/labels" in path: self.labels[7] = body["labels"]; return 200, []
        return 500, {"message": f"unexpected {method} {path}"}
    def tree_paths(self): return {e["path"] for e in self.trees["tree1"]["tree"]}
    def blob_for(self, path):
        sha = next(e["sha"] for e in self.trees["tree1"]["tree"] if e["path"] == path); return self.blobs[sha]

class FakeApp:
    def __init__(self, gh): self.gh = gh
    def client(self):
        from api.github_client import GitHubClient
        return GitHubClient("o/r", "tok", transport=self.gh)

@pytest.fixture
def gh(): return FakeGitHub()

@pytest.fixture
def client_gh(db, pg_dsn, gh):
    from fastapi.testclient import TestClient
    from api.app import create_app
    with TestClient(create_app(pg_dsn, db=db, github=FakeApp(gh)), client=("127.0.0.1", 50000)) as c:
        yield c

def _accepted_submission(client, lab, worker, maintainer, kind="lean", payload=PAYLOAD, pid=None):
    pid = pid or _problem(client, lab)
    sid = client.post("/submissions", params={"problem_id": pid, "kind": kind, "claimed_status": "SOLVED_FORMAL", "summary": "proof of Foo.t"},
                      headers={**lab["headers"], "X-Manifest": _manifest(theorems=["Foo.t"] if kind == "lean" else []), "Content-Type": "application/gzip"},
                      content=payload).json()["submission_id"]
    if kind == "lean":
        job = client.post("/worker/lease", headers=worker["headers"]).json()
        client.post("/worker/verdict", json={"id": sid, "lease_token": job["lease_token"], "build_verdict": "pass", "toolchain": "leanprover/lean4:v4.37.0-rc1 / mathlib abc",
                                             "checked_statement": "Foo.t : True", "axioms": ["propext"], "log": "ok"}, headers=worker["headers"])
    client.post(f"/submissions/{sid}/review", json={"gate": "fidelity", "verdict": "pass", "report": "matches the source"}, headers=maintainer["headers"])
    return pid, sid

def test_filter_payload_and_ledger_line_units():
    from api.archive import filter_payload, ledger_line, status_for, ArchiveError
    files = filter_payload(PAYLOAD, "p1")
    assert set(files) == {"lean/Foo.lean", "writeup.tex", "verification.md"}
    with pytest.raises(ArchiveError, match="exceeds"):
        filter_payload(_tgz({"big.txt": b"x" * (2 * 1024 * 1024 + 1)}), "p1")
    base = {"id": "11111111-2222-3333-4444-555555555555", "lab_id": "aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee", "kind": "lean", "summary": "s", "manifest": {"theorems": ["Foo.t"]},
            "build_verdict": "pass", "toolchain": "t", "axioms": ["propext"], "fidelity_verdict": "pass", "novelty_verdict": "new", "accepted_at": "x"}
    prob = {"canonical_slug": "p1", "title": "P"}
    assert status_for(base) == "SOLVED_FORMAL" and status_for({**base, "novelty_verdict": "known"}) == "KNOWN_RESULT"
    assert status_for({**base, "fidelity_verdict": "partial"}) == "PARTIAL" and status_for({**base, "kind": "informal", "accepted_at": None}) == "UNVERIFIED"
    line = ledger_line(base, prob)
    assert line["submitted_by"] == "lab-aaaaaa" and line["lean"] == "yes" and line["submission_id"] == base["id"] and line["novelty"] == "new"
    assert {"slug", "status", "result_summary", "verification_level", "lean", "novelty", "submitted_by", "submission_id", "t"} <= set(line)
    assert ledger_line({**base, "fidelity_verdict": "partial"}, prob)["lean"] == "partial"

def test_review_completing_third_gate_opens_the_pr(client_gh, lab, worker, maintainer, db, gh):
    pid, sid = _accepted_submission(client_gh, lab, worker, maintainer)
    r = client_gh.post(f"/submissions/{sid}/review", json={"gate": "novelty", "verdict": "new", "report": "nothing found"}, headers=maintainer["headers"])
    assert r.json()["accepted"] is True
    d = client_gh.get(f"/submissions/{sid}", headers=lab["headers"]).json()
    assert d["archive_state"] == "opened" and d["archive_pr"] == "https://github.com/o/r/pull/7"
    id6 = sid.replace("-", "")[:6]
    assert f"refs/heads/bot/p1-{id6}" in gh.refs and gh.labels[7] == ["bot"]
    d6 = f"problems/p1/submissions/{id6}"
    # the submission's own files all go under submissions/<id6>/; a new slug also gets the three top-level files lint needs
    assert gh.tree_paths() == {f"{d6}/lean/Foo.lean", f"{d6}/writeup.tex", f"{d6}/verification.md", f"{d6}/review/fidelity.md",
                               f"{d6}/review/novelty.md", f"{d6}/verification-shared.md",
                               "problems/p1/statement.md", "problems/p1/writeup.tex", "problems/p1/verification-shared.md", "ledger.jsonl"}
    ledger = gh.blob_for("ledger.jsonl").decode().splitlines()
    assert ledger[0] == '{"slug": "old", "status": "OPEN"}' and len(ledger) == 2
    rec = json.loads(ledger[1])
    assert rec["status"] == "SOLVED_FORMAL" and rec["submission_id"] == sid and rec["submitted_by"] == f"lab-{lab['id'].replace('-', '')[:6]}" and rec["slug"] == "p1"
    assert "Foo.t : True" in gh.pulls[0]["body"] and gh.pulls[0]["base"] == "main" and gh.pulls[0]["head"] == f"bot/p1-{id6}"
    assert "matches the source" in gh.blob_for(f"{d6}/review/fidelity.md").decode()
    assert "Foo.t : True" in gh.blob_for(f"{d6}/verification-shared.md").decode()
    assert gh.blob_for("problems/p1/writeup.tex") == gh.blob_for(f"{d6}/writeup.tex")
    assert f"submissions/{id6}/verification-shared.md" in gh.blob_for("problems/p1/verification-shared.md").decode()
    assert f"`{d6}/lean/Foo.lean`" in gh.pulls[0]["body"]

def test_statement_md_not_rewritten_when_present_on_main(client_gh, lab, worker, maintainer, gh):
    gh.files["problems/p1/statement.md"] = b"# existing\n"
    pid, sid = _accepted_submission(client_gh, lab, worker, maintainer)
    client_gh.post(f"/submissions/{sid}/review", json={"gate": "novelty", "verdict": "new", "report": "r"}, headers=maintainer["headers"])
    assert "problems/p1/statement.md" not in gh.tree_paths()

def test_second_submission_for_a_slug_adds_only_its_own_directory(client_gh, lab, worker, maintainer, gh):
    for f in ("statement.md", "writeup.tex", "verification-shared.md"):
        gh.files[f"problems/p1/{f}"] = b"already on main\n"
    pid, sid = _accepted_submission(client_gh, lab, worker, maintainer)
    client_gh.post(f"/submissions/{sid}/review", json={"gate": "novelty", "verdict": "new", "report": "r"}, headers=maintainer["headers"])
    id6 = sid.replace("-", "")[:6]
    assert gh.tree_paths() - {"ledger.jsonl"} and all(p.startswith(f"problems/p1/submissions/{id6}/") for p in gh.tree_paths() - {"ledger.jsonl"})

def test_submission_directory_already_on_main_is_refused(client, lab, worker, maintainer, db):
    from api.archive import run_pending
    from api.github_client import GitHubClient
    pid, sid = _accepted_submission(client, lab, worker, maintainer)
    client.post(f"/submissions/{sid}/review", json={"gate": "novelty", "verdict": "new", "report": "r"}, headers=maintainer["headers"])
    id6 = sid.replace("-", "")[:6]
    g = FakeGitHub(files={f"problems/p1/submissions/{id6}/verification-shared.md": b"another submission's record\n"})
    assert run_pending(db, GitHubClient("o/r", "tok", transport=g)) == [(sid, "failed: submission directory collision")]
    assert "trees" not in str(g.calls)

def _git(r, *a):
    return subprocess.run(["git", "-C", str(r), *a], check=True, capture_output=True, text=True).stdout

def _gh_from_main(repo):
    names = [n for n in _git(repo, "ls-tree", "-r", "--name-only", "main").splitlines()]
    return FakeGitHub(files={n: subprocess.run(["git", "-C", str(repo), "show", f"main:{n}"], check=True, capture_output=True).stdout for n in names})

def _pr_branch(repo, gh, branch):
    """Lay the bot's tree (base = main) onto a branch of a real git repo, as GitHub would."""
    _git(repo, "checkout", "-q", "-B", branch, "main")
    for e in gh.trees["tree1"]["tree"]:
        p = repo / e["path"]; p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(gh.blobs[e["sha"]])
    _git(repo, "add", "-A"); _git(repo, "commit", "-qm", branch)

def test_two_submissions_for_one_slug_both_pass_the_shape_check_and_the_ledger_lint(client, lab, lab2, worker, maintainer, db, tmp_path, monkeypatch):
    """End to end against the real checkers: the first PR for a new slug passes check_archive_pr.py and leaves a tree that
    passes lint_ledger.py; after it merges, a second accepted submission for the same slug yields a PR that adds only
    problems/<slug>/submissions/<id6>/ plus one ledger line, and passes both checkers again."""
    import sys
    from pathlib import Path
    from api.archive import run_pending
    from api.github_client import GitHubClient
    scripts = str(Path(__file__).resolve().parents[2] / "scripts")
    monkeypatch.syspath_prepend(scripts)
    import check_archive_pr, ledger as ledger_mod, lint_ledger
    monkeypatch.setattr(ledger_mod, "ROOT", ledger_mod.ROOT); monkeypatch.setattr(ledger_mod, "LEDGER", ledger_mod.LEDGER)
    repo = tmp_path / "repo"; repo.mkdir()
    _git(repo, "init", "-q", "-b", "main"); _git(repo, "config", "user.email", "t@t"); _git(repo, "config", "user.name", "t")
    (repo / "ledger.jsonl").write_text('{"slug": "old", "status": "OPEN"}\n')
    (repo / "problems/old").mkdir(parents=True); (repo / "problems/old/statement.md").write_text("# old\n")
    _git(repo, "add", "-A"); _git(repo, "commit", "-qm", "base")
    pid, sid1 = _accepted_submission(client, lab, worker, maintainer)
    client.post(f"/submissions/{sid1}/review", json={"gate": "novelty", "verdict": "new", "report": "r"}, headers=maintainer["headers"])
    _, sid2 = _accepted_submission(client, lab2, worker, maintainer, pid=pid)
    client.post(f"/submissions/{sid2}/review", json={"gate": "novelty", "verdict": "new", "report": "r"}, headers=maintainer["headers"])
    for n, sid in enumerate((sid1, sid2)):
        gh = _gh_from_main(repo)
        assert run_pending(db, GitHubClient("o/r", "tok", transport=gh), limit=1)[0][0] == sid
        id6 = sid.replace("-", "")[:6]
        _pr_branch(repo, gh, f"bot/p1-{id6}")
        added = _git(repo, "diff", "--name-status", "main...HEAD").split("\n")
        added = [l.split("\t") for l in added if l]
        assert check_archive_pr.check(str(repo), "main", "HEAD") == [], added
        outside = {p for s, p in added if p != "ledger.jsonl" and not p.startswith(f"problems/p1/submissions/{id6}/")}
        assert outside == (set() if n else {"problems/p1/statement.md", "problems/p1/writeup.tex", "problems/p1/verification-shared.md"})
        assert all(s == "A" for s, p in added if p != "ledger.jsonl")
        assert lint_ledger.main(root=str(repo)) == 0
        _git(repo, "checkout", "-q", "main"); _git(repo, "merge", "-q", "--ff-only", f"bot/p1-{id6}")

def test_informal_gets_a_pr_labelled_informal(client_gh, lab, worker, maintainer, gh):
    pid, sid = _accepted_submission(client_gh, lab, worker, maintainer, kind="informal", payload=_tgz({"writeup.tex": b"x", "verification.md": b"v"}))
    client_gh.post(f"/submissions/{sid}/review", json={"gate": "novelty", "verdict": "new", "report": "r"}, headers=maintainer["headers"])
    assert gh.labels[7] == ["bot", "informal"] and json.loads(gh.blob_for("ledger.jsonl").decode().splitlines()[1])["status"] == "UNVERIFIED"
    assert "never auto-merged" in gh.pulls[0]["body"]

def test_failed_archive_is_retried_from_health_and_capped(client, lab, worker, maintainer, db):
    from api.archive import run_pending, MAX_ATTEMPTS
    from api.github_client import GitHubClient
    pid, sid = _accepted_submission(client, lab, worker, maintainer)
    client.post(f"/submissions/{sid}/review", json={"gate": "novelty", "verdict": "new", "report": "r"}, headers=maintainer["headers"])
    assert client.get("/health").json()["archive_pending"] == 1   # no GitHub app configured on this client: stays pending
    broken = GitHubClient("o/r", "tok", transport=FakeGitHub(fail_on="/git/blobs"))
    for i in range(MAX_ATTEMPTS):
        out = run_pending(db, broken); assert out and out[0][1].startswith("failed")
        # backdate so the next attempt's exponential backoff (5 * 2**attempts-1 minutes) is already due
        db.exec("UPDATE submissions SET archive_at=now() - interval '1 hour' WHERE id=%s", (sid,))
    row = db.one("SELECT archive_state, archive_attempts, archive_error FROM submissions WHERE id=%s", (sid,))
    assert row["archive_state"] == "failed" and row["archive_attempts"] == MAX_ATTEMPTS and "502" in row["archive_error"]
    assert run_pending(db, broken) == [] and client.get("/health").json()["archive_pending"] == 0
    ok = GitHubClient("o/r", "tok", transport=FakeGitHub())
    db.exec("UPDATE submissions SET archive_attempts=0 WHERE id=%s", (sid,))
    assert run_pending(db, ok)[0][1].startswith("https://") and db.one("SELECT archive_state FROM submissions WHERE id=%s", (sid,))["archive_state"] == "opened"

def test_fresh_failed_row_is_not_retried_by_health_or_run_pending(client, lab, worker, maintainer, db):
    """A failed row still inside its backoff window is a no-op: /health does not schedule a run, and run_pending
    does not touch it, so a flapping probe or a brief GitHub outage cannot burn through MAX_ATTEMPTS quickly."""
    from api.archive import run_pending
    from api.github_client import GitHubClient
    pid, sid = _accepted_submission(client, lab, worker, maintainer)
    client.post(f"/submissions/{sid}/review", json={"gate": "novelty", "verdict": "new", "report": "r"}, headers=maintainer["headers"])
    broken = GitHubClient("o/r", "tok", transport=FakeGitHub(fail_on="/git/blobs"))
    assert run_pending(db, broken)[0][1].startswith("failed")   # attempt 1: archive_attempts=1, archive_at=now()
    row = db.one("SELECT archive_attempts, archive_at FROM submissions WHERE id=%s", (sid,))
    assert row["archive_attempts"] == 1
    # fresh failure (archive_at just now): still well inside the 5-minute backoff for attempt 1
    assert client.get("/health").json()["archive_pending"] == 0
    assert run_pending(db, broken) == []

def test_github_app_jwt_and_installation_token():
    import jwt
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric import rsa
    from api.github_app import GitHubApp, from_env
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    pem = key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()).decode()
    pub = key.public_key().public_bytes(serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo)
    calls = []
    def t(method, url, body, headers):
        calls.append((method, url, headers["Authorization"]))
        if url.endswith("/repos/o/r/installation"): return 200, {"id": 42}
        if url.endswith("/app/installations/42/access_tokens"): return 201, {"token": "ghs_x", "expires_at": "2099-01-01T00:00:00Z"}
        return 500, {}
    app = GitHubApp("123", pem, "o/r", transport=t, now=lambda: 1_700_000_000)
    claims = jwt.decode(app.jwt(), pub, algorithms=["RS256"], options={"verify_exp": False, "verify_iat": False})
    assert claims["iss"] == "123" and claims["exp"] - claims["iat"] == 600
    assert app.installation_token() == "ghs_x" and app.installation_token() == "ghs_x" and len(calls) == 2
    assert app.client()._headers()["Authorization"] == "Bearer ghs_x"
    assert from_env({}) is None and from_env({"GITHUB_APP_ID": "1", "GITHUB_APP_PRIVATE_KEY": pem.replace("\n", "\\n"), "GITHUB_REPO": "o/r"}).key == pem

# ---- additional coverage: network isolation, auth details, payload security, idempotency, retries, safety ----

@pytest.fixture(autouse=True)
def _no_network(monkeypatch):
    """No test in this module may reach GitHub: every transport is a fake, and urlopen fails loudly if called."""
    import urllib.request
    def refuse(*a, **k): raise AssertionError("network access attempted in a test")
    monkeypatch.setattr(urllib.request, "urlopen", refuse)
    for k in ("GITHUB_APP_ID", "GITHUB_APP_PRIVATE_KEY", "GITHUB_REPO"):
        monkeypatch.delenv(k, raising=False)

def _tar_with(members):
    """members: list of (name, type, data_or_linkname)."""
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w:gz") as t:
        for name, kind, data in members:
            ti = tarfile.TarInfo(name)
            if kind == "file":
                ti.size = len(data); t.addfile(ti, io.BytesIO(data))
            else:
                ti.type = tarfile.SYMTYPE if kind == "sym" else tarfile.LNKTYPE; ti.linkname = data; t.addfile(ti)
    return buf.getvalue()

def _rsa_pem():
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric import rsa
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    pem = key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()).decode()
    return pem, key.public_key().public_bytes(serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo)

def test_jwt_claims_installation_discovery_and_token_refresh():
    import jwt
    from api.github_app import GitHubApp, from_env
    pem, pub = _rsa_pem()
    clock = {"t": 1_700_000_000}
    calls = []
    def t(method, url, body, headers):
        calls.append((method, url))
        assert "api.github.com" in url
        if method == "GET" and url.endswith("/repos/o/r/installation"): return 200, {"id": 42}
        if method == "POST" and url.endswith("/app/installations/42/access_tokens"):
            n = sum(1 for c in calls if c[1].endswith("access_tokens"))
            return 201, {"token": f"ghs_{n}", "expires_at": "2023-11-14T23:13:20Z"}   # = 1_700_003_600, one hour after the start clock
        return 500, {}
    app = GitHubApp(123, pem, "o/r", transport=t, now=lambda: clock["t"])
    claims = jwt.decode(app.jwt(), pub, algorithms=["RS256"], options={"verify_exp": False, "verify_iat": False})
    assert claims["iss"] == "123" and claims["iat"] == clock["t"] - 60 and 0 < claims["exp"] - clock["t"] <= 600
    assert jwt.get_unverified_header(app.jwt())["alg"] == "RS256"
    assert app.installation_token() == "ghs_1"
    assert calls[0] == ("GET", "https://api.github.com/repos/o/r/installation")
    clock["t"] = 1_700_003_600 - 301                     # just over five minutes left: cached
    assert app.installation_token() == "ghs_1"
    clock["t"] = 1_700_003_600 - 299                     # inside the five-minute margin: refreshed
    assert app.installation_token() == "ghs_2"
    assert sum(1 for c in calls if c[1].endswith("/installation")) == 1   # installation id is discovered once
    # partial configuration disables the archive; secrets never appear in repr
    assert from_env({"GITHUB_APP_ID": "1", "GITHUB_REPO": "o/r"}) is None
    assert from_env({"GITHUB_APP_ID": "1", "GITHUB_APP_PRIVATE_KEY": pem}) is None
    assert "PRIVATE KEY" not in repr(app) and "ghs_" not in repr(app) and "ghs_" not in repr(app.client())

def test_stale_installation_id_is_rediscovered_after_a_404():
    """The installation id is cached, but the App can be reinstalled under a new installation; a 404 minting a
    token for the cached id means it is stale. Clear it and retry the whole lookup once rather than failing."""
    from api.github_app import GitHubApp
    pem, pub = _rsa_pem()
    calls = []
    def t(method, url, body, headers):
        calls.append((method, url))
        if method == "GET" and url.endswith("/repos/o/r/installation"):
            n = sum(1 for c in calls if c[1].endswith("/installation"))
            return 200, {"id": 42 if n == 1 else 99}
        if method == "POST" and url.endswith("/app/installations/42/access_tokens"):
            return 404, {"message": "Not Found"}
        if method == "POST" and url.endswith("/app/installations/99/access_tokens"):
            return 201, {"token": "ghs_fresh", "expires_at": "2099-01-01T00:00:00Z"}
        return 500, {}
    app = GitHubApp("123", pem, "o/r", transport=t, now=lambda: 1_700_000_000)
    assert app.installation_token() == "ghs_fresh"
    assert [c[1].rsplit("/", 2)[-2:] for c in calls] == [["r", "installation"], ["42", "access_tokens"],
                                                           ["r", "installation"], ["99", "access_tokens"]]
    assert app._installation == 99   # the stale id was replaced, not merely retried

def test_404_on_token_request_without_rediscovery_still_raises():
    """If the reinstall lookup also fails to produce a usable installation (same id, still 404), the error
    propagates -- this is not an infinite-retry loop, just one extra attempt."""
    from api.github_app import GitHubApp
    from api.github_client import GitHubError
    pem, pub = _rsa_pem()
    def t(method, url, body, headers):
        if method == "GET" and url.endswith("/repos/o/r/installation"): return 200, {"id": 42}
        if method == "POST" and url.endswith("/access_tokens"): return 404, {"message": "Not Found"}
        return 500, {}
    app = GitHubApp("123", pem, "o/r", transport=t, now=lambda: 1_700_000_000)
    with pytest.raises(GitHubError):
        app.installation_token()

def test_filter_payload_security_rules():
    from api.archive import filter_payload, ArchiveError
    for bad in ([("a.md", "sym", "/etc/passwd")], [("a.md", "file", b"x"), ("b.md", "lnk", "a.md")],
                [("../x.md", "file", b"x")], [("problems/other/x.md", "file", b"x")], [("/abs.md", "file", b"x")]):
        with pytest.raises(ArchiveError):
            filter_payload(_tar_with(bad), "p1")
    files = filter_payload(_tar_with([("problems/p1/a.md", "file", b"a"), ("problems/p1/sub/b.LEAN", "file", b"b"), ("c.sage", "file", b"c"),
                                      ("statement.md", "file", b"forged"), ("verification-shared.md", "file", b"forged"),
                                      ("review/fidelity.md", "file", b"forged"), ("data.bin", "file", b"\0")]), "p1")
    assert files == {"a.md": b"a", "c.sage": b"c"}   # reserved bot-written paths and non-allowlisted extensions are dropped
    assert filter_payload(_tgz({"a.txt": b"x" * (2 * 1024 * 1024)}), "p1")   # exactly 2 MiB is allowed
    with pytest.raises(ArchiveError, match="exceeds"):
        filter_payload(_tgz({"a.txt": b"x" * (1024 * 1024), "b.md": b"y" * (1024 * 1024 + 1)}), "p1")

def test_filter_payload_drops_reserved_paths_case_insensitively():
    from api.archive import filter_payload
    files = filter_payload(_tar_with([("Statement.MD", "file", b"forged"), ("Verification-Shared.md", "file", b"forged"),
                                      ("REVIEW/fidelity.md", "file", b"forged"), ("Review/x.md", "file", b"forged"),
                                      ("ok.md", "file", b"real")]), "p1")
    assert files == {"ok.md": b"real"}

def test_ledger_line_written_to_the_pr_is_pure_ascii_json(client_gh, lab, maintainer, gh):
    """json.dumps with ensure_ascii=False lets U+2028/U+0085 (line/next-line separators) through raw, which some
    JSON Lines readers split on; ensure_ascii=True escapes them to \\u codes so every ledger line is one physical line."""
    pid = _problem(client_gh, lab)
    summary = "line one line two\u0085done"
    sid = client_gh.post("/submissions", params={"problem_id": pid, "kind": "informal", "claimed_status": "SOLVED_INFORMAL", "summary": summary},
                         headers={**lab["headers"], "X-Manifest": _manifest(theorems=[]), "Content-Type": "application/gzip"},
                         content=_tgz({"writeup.tex": b"x", "verification.md": b"v"})).json()["submission_id"]
    for gate, v in (("fidelity", "pass"), ("novelty", "new")):
        client_gh.post(f"/submissions/{sid}/review", json={"gate": gate, "verdict": v, "report": "r"}, headers=maintainer["headers"])
    ledger_bytes = gh.blob_for("ledger.jsonl")
    added = ledger_bytes.decode().splitlines()[1]
    assert " ".encode() not in ledger_bytes and "\u0085".encode() not in ledger_bytes
    assert json.loads(added)["submission_id"] == sid   # still valid JSON on its own line

def test_pr_body_flattens_untrusted_summary_and_fences_statement():
    from api.archive import pr_body, ledger_line
    sub = {"id": "11111111-2222-3333-4444-555555555555", "lab_id": "aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee", "kind": "lean",
           "summary": "line one\n\n# Heading @alice <img src=x> ```\n[click](http://evil)", "manifest": {"theorems": ["Foo.t"]},
           "build_verdict": "pass", "toolchain": "t", "axioms": [], "fidelity_verdict": "pass", "novelty_verdict": "new",
           "accepted_at": "x", "checked_statement": "Foo.t : True\n```\n@bob injected"}
    prob = {"canonical_slug": "p1", "title": "P", "source_citation": "S"}
    body = pr_body(sub, prob, {"problems/p1/a.md": b"a"}, ledger_line(sub, prob))
    assert "untrusted" in body.lower()
    line = next(l for l in body.splitlines() if "Heading" in l)
    assert "line one" in line and "[click]" in line                     # flattened onto one line
    assert not any(l.startswith("# Heading") for l in body.splitlines())
    assert line.count("`") == 2 and line.rstrip().endswith("`")         # one inline code span, no backticks of its own
    assert "@alice" not in body.replace(line, "")
    # the checked statement cannot close its fence early
    fence = next(l for l in body.splitlines() if l.startswith("````"))
    assert fence.rstrip("lean").strip("`") == "" and len(fence.rstrip("lean")) >= 4

def test_open_archive_pr_is_idempotent_once_opened(client_gh, lab, worker, maintainer, db, gh):
    from api.archive import open_archive_pr, run_pending
    from api.github_client import GitHubClient
    pid, sid = _accepted_submission(client_gh, lab, worker, maintainer)
    client_gh.post(f"/submissions/{sid}/review", json={"gate": "novelty", "verdict": "new", "report": "r"}, headers=maintainer["headers"])
    assert len(gh.pulls) == 1
    other = FakeGitHub()
    assert open_archive_pr(db, GitHubClient("o/r", "tok", transport=other), sid) == "https://github.com/o/r/pull/7"
    assert other.calls == [] and run_pending(db, GitHubClient("o/r", "tok", transport=other)) == [] and other.calls == []
    # a further review call does not re-open it either
    client_gh.post(f"/submissions/{sid}/review", json={"gate": "novelty", "verdict": "new", "report": "r2"}, headers=maintainer["headers"])
    assert len(gh.pulls) == 1

def test_stale_opening_is_retried_after_ten_minutes_and_reuses_branch_and_pr(client, lab, worker, maintainer, db):
    from api.archive import run_pending, branch_name, pr_marker
    from api.github_client import GitHubClient
    pid, sid = _accepted_submission(client, lab, worker, maintainer)
    client.post(f"/submissions/{sid}/review", json={"gate": "novelty", "verdict": "new", "report": "r"}, headers=maintainer["headers"])
    db.exec("UPDATE submissions SET archive_state='opening', archive_attempts=1, archive_at=now() - interval '1 minute' WHERE id=%s", (sid,))
    assert run_pending(db, GitHubClient("o/r", "tok", transport=FakeGitHub())) == []      # a live attempt is left alone
    db.exec("UPDATE submissions SET archive_at=now() - interval '11 minutes' WHERE id=%s", (sid,))
    # the crashed attempt had already pushed the branch and opened the PR, both for this same submission
    class Crashed(FakeGitHub):
        def __call__(self, method, url, body, headers):
            path = url.split("api.github.com", 1)[1]
            if method == "POST" and path.endswith("/git/refs"): self.calls.append((method, url, body)); return 422, {"message": "Reference already exists"}
            if method == "GET" and f"/git/ref/heads/{branch_name('p1', sid)}" in path:
                self.calls.append((method, url, body)); return 200, {"object": {"sha": "crashed-sha"}}
            if method == "GET" and "/git/commits/crashed-sha" in path:
                self.calls.append((method, url, body)); return 200, {"message": f"earlier attempt\n\nsubmission {sid}\n"}
            if method == "PATCH" and "/git/refs/heads/bot/" in path: self.calls.append((method, url, body)); self.patched = (path, body); return 200, {}
            if method == "POST" and path.endswith("/pulls"): self.calls.append((method, url, body)); return 422, {"message": "A pull request already exists"}
            if method == "GET" and "/pulls?" in path:
                self.calls.append((method, url, body)); self.listed = path
                return 200, [{"number": 7, "html_url": "https://github.com/o/r/pull/7", "head": {"ref": branch_name("p1", sid)},
                              "body": f"{pr_marker(sid)}\n\nAutomated archive PR for shared-ledger submission `{sid}` (lean) ..."}]
            return super().__call__(method, url, body, headers)
    g = Crashed()
    out = run_pending(db, GitHubClient("o/r", "tok", transport=g))
    assert out == [(sid, "https://github.com/o/r/pull/7")]
    assert g.patched[1]["force"] is True and g.patched[0].endswith(f"/git/refs/heads/{branch_name('p1', sid)}")
    assert "head=o%3A" in g.listed or "head=o:" in g.listed
    row = db.one("SELECT archive_state, archive_attempts, archive_pr FROM submissions WHERE id=%s", (sid,))
    assert row["archive_state"] == "opened" and row["archive_attempts"] == 2 and g.labels[7] == ["bot"]

def test_branch_name_collision_with_a_different_submission_is_refused(client, lab, worker, maintainer, db):
    """branch_name truncates the id to 6 hex chars, so a different submission could already own the branch (and
    its PR). The bot must not force-update that branch or adopt that PR: it must fail the row instead."""
    from api.archive import run_pending, branch_name
    from api.github_client import GitHubClient
    pid, sid = _accepted_submission(client, lab, worker, maintainer)
    client.post(f"/submissions/{sid}/review", json={"gate": "novelty", "verdict": "new", "report": "r"}, headers=maintainer["headers"])
    other_sid = "99999999-9999-9999-9999-999999999999"

    class Collision(FakeGitHub):
        def __call__(self, method, url, body, headers):
            path = url.split("api.github.com", 1)[1]
            if method == "POST" and path.endswith("/git/refs"): self.calls.append((method, url, body)); return 422, {"message": "Reference already exists"}
            if method == "GET" and f"/git/ref/heads/{branch_name('p1', sid)}" in path:
                self.calls.append((method, url, body)); return 200, {"object": {"sha": "other-sha"}}
            if method == "GET" and "/git/commits/other-sha" in path:
                self.calls.append((method, url, body))
                return 200, {"message": f"archive: other-problem (SOLVED_FORMAL) from lab-aaaaaa\n\nsubmission {other_sid}\n"}
            return super().__call__(method, url, body, headers)
    g = Collision()
    out = run_pending(db, GitHubClient("o/r", "tok", transport=g))
    assert out == [(sid, "failed: branch name collision")]
    assert not any(c[0] == "PATCH" for c in g.calls) and not any(c[1].endswith("/pulls") for c in g.calls)
    row = db.one("SELECT archive_state, archive_error FROM submissions WHERE id=%s", (sid,))
    assert row["archive_state"] == "failed" and row["archive_error"] == "branch name collision"

def test_acceptance_on_the_worker_verdict_path_opens_the_pr(client_gh, lab, worker, maintainer, db, gh):
    pid = _problem(client_gh, lab)
    sid = client_gh.post("/submissions", params={"problem_id": pid, "kind": "lean", "claimed_status": "SOLVED_FORMAL", "summary": "s"},
                         headers={**lab["headers"], "X-Manifest": _manifest(theorems=["Foo.t"]), "Content-Type": "application/gzip"},
                         content=PAYLOAD).json()["submission_id"]
    client_gh.post(f"/submissions/{sid}/review", json={"gate": "fidelity", "verdict": "pass", "report": "ok"}, headers=maintainer["headers"])
    client_gh.post(f"/submissions/{sid}/review", json={"gate": "novelty", "verdict": "new", "report": "ok"}, headers=maintainer["headers"])
    assert db.one("SELECT archive_state FROM submissions WHERE id=%s", (sid,))["archive_state"] is None and gh.pulls == []
    job = client_gh.post("/worker/lease", headers=worker["headers"]).json()
    r = client_gh.post("/worker/verdict", json={"id": sid, "lease_token": job["lease_token"], "build_verdict": "pass", "toolchain": "t",
                                               "checked_statement": "Foo.t : True", "axioms": [], "log": "ok"}, headers=worker["headers"])
    assert r.json()["accepted"] is True
    row = db.one("SELECT archive_state, archive_pr FROM submissions WHERE id=%s", (sid,))
    assert row["archive_state"] == "opened" and row["archive_pr"] == "https://github.com/o/r/pull/7" and len(gh.pulls) == 1

def test_worker_verdict_path_without_github_leaves_pending(client, lab, worker, maintainer, db):
    pid = _problem(client, lab)
    sid = client.post("/submissions", params={"problem_id": pid, "kind": "lean", "claimed_status": "SOLVED_FORMAL", "summary": "s"},
                      headers={**lab["headers"], "X-Manifest": _manifest(theorems=["Foo.t"]), "Content-Type": "application/gzip"},
                      content=PAYLOAD).json()["submission_id"]
    for gate, v in (("fidelity", "pass"), ("novelty", "new")):
        client.post(f"/submissions/{sid}/review", json={"gate": gate, "verdict": v, "report": "ok"}, headers=maintainer["headers"])
    job = client.post("/worker/lease", headers=worker["headers"]).json()
    client.post("/worker/verdict", json={"id": sid, "lease_token": job["lease_token"], "build_verdict": "pass", "toolchain": "t",
                                         "checked_statement": "Foo.t : True", "axioms": [], "log": "ok"}, headers=worker["headers"])
    assert db.one("SELECT archive_state FROM submissions WHERE id=%s", (sid,))["archive_state"] == "pending"

def test_ledger_is_appended_even_without_trailing_newline(client_gh, lab, worker, maintainer, gh):
    gh.files["ledger.jsonl"] = b'{"slug": "a"}\n{"slug": "b"}'
    pid, sid = _accepted_submission(client_gh, lab, worker, maintainer)
    client_gh.post(f"/submissions/{sid}/review", json={"gate": "novelty", "verdict": "new", "report": "r"}, headers=maintainer["headers"])
    lines = gh.blob_for("ledger.jsonl").decode().split("\n")
    assert lines[:2] == ['{"slug": "a"}', '{"slug": "b"}'] and json.loads(lines[2])["submission_id"] == sid and lines[3] == "" and len(lines) == 4

def test_background_task_never_raises_and_never_logs_secrets(db, caplog):
    import logging
    from types import SimpleNamespace
    from api.archive import schedule
    class Bg:
        def __init__(self): self.tasks = []
        def add_task(self, fn, *a, **k): self.tasks.append((fn, a, k))
    assert schedule(Bg(), SimpleNamespace(state=SimpleNamespace(github=None, db=db))) is False
    class BoomApp:
        def client(self): raise RuntimeError("cannot mint token ghs_SECRET")
    class BoomDb:
        def one(self, *a, **k): raise RuntimeError("db down")
        def exec(self, *a, **k): raise RuntimeError("db down")
    for app_state in (SimpleNamespace(github=BoomApp(), db=db), SimpleNamespace(github=FakeApp(FakeGitHub()), db=BoomDb())):
        bg = Bg()
        assert schedule(bg, SimpleNamespace(state=app_state)) is True
        with caplog.at_level(logging.DEBUG):
            for fn, a, k in bg.tasks:
                fn(*a, **k)   # must not raise
    assert "ghs_SECRET" not in caplog.text

def test_failure_records_error_without_the_token(client, lab, worker, maintainer, db):
    from api.archive import run_pending
    from api.github_client import GitHubClient
    pid, sid = _accepted_submission(client, lab, worker, maintainer)
    client.post(f"/submissions/{sid}/review", json={"gate": "novelty", "verdict": "new", "report": "r"}, headers=maintainer["headers"])
    run_pending(db, GitHubClient("o/r", "ghs_TOPSECRET", transport=FakeGitHub(fail_on="/pulls")))
    row = db.one("SELECT archive_state, archive_attempts, archive_error FROM submissions WHERE id=%s", (sid,))
    assert row["archive_state"] == "failed" and row["archive_attempts"] == 1 and "502" in row["archive_error"] and "ghs_" not in row["archive_error"]

class _FakeGHPulls:
    """Duck-typed GitHub stand-in for exactly what `_open_or_find_pull` calls: `create_pull` always collides
    (422), and `list_pulls` returns one open PR for the branch with a caller-supplied body."""
    repo = "o/r"
    def __init__(self, body): self.body = body
    def create_pull(self, title, head, base, body):
        from api.github_client import GitHubError
        raise GitHubError(422, "A pull request already exists")
    def list_pulls(self, state="open", head=None):
        return [{"number": 7, "html_url": "https://github.com/o/r/pull/7", "head": {"ref": "bot/p1-abc123"}, "body": self.body}]

def test_open_or_find_pull_refuses_a_marker_spoofed_via_the_summary():
    """The summer-spoof: a lab's untrusted `summary` could contain the literal text `submission <sid>` further
    down the body. That must not be enough -- only an exact match on the body's FIRST LINE against the
    bot-authored marker for THIS sid may cause the PR to be adopted."""
    from api.archive import _open_or_find_pull, ArchiveError, pr_marker
    sid = "11111111-2222-3333-4444-555555555555"
    other_sid = "99999999-9999-9999-9999-999999999999"
    spoofed = f"{pr_marker(other_sid)}\n\nSome submitter text that happens to mention submission `{sid}` right here."
    with pytest.raises(ArchiveError, match="branch name collision"):
        _open_or_find_pull(_FakeGHPulls(spoofed), "bot/p1-abc123", "title", "body", sid)

def test_open_or_find_pull_accepts_when_the_first_line_is_the_matching_marker():
    from api.archive import _open_or_find_pull, pr_marker
    sid = "11111111-2222-3333-4444-555555555555"
    body = f"{pr_marker(sid)}\n\nAutomated archive PR for shared-ledger submission `{sid}` (lean) by `lab-aaaaaa`."
    pr = _open_or_find_pull(_FakeGHPulls(body), "bot/p1-abc123", "title", "body", sid)
    assert pr == {"number": 7, "html_url": "https://github.com/o/r/pull/7", "head": {"ref": "bot/p1-abc123"}, "body": body}

def test_pr_body_starts_with_the_bot_authored_marker_line():
    from api.archive import pr_body, ledger_line, pr_marker
    sub = {"id": "11111111-2222-3333-4444-555555555555", "lab_id": "aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee", "kind": "lean",
           "summary": f"submission {'11111111-2222-3333-4444-555555555555'}", "manifest": {"theorems": ["Foo.t"]},
           "build_verdict": "pass", "toolchain": "t", "axioms": [], "fidelity_verdict": "pass", "novelty_verdict": "new",
           "accepted_at": "x", "checked_statement": "Foo.t : True"}
    prob = {"canonical_slug": "p1", "title": "P", "source_citation": "S"}
    body = pr_body(sub, prob, {"problems/p1/a.md": b"a"}, ledger_line(sub, prob))
    assert body.splitlines()[0] == pr_marker(sub["id"]) == "<!-- kogaion-archive submission 11111111-2222-3333-4444-555555555555 -->"
