"""GitHub App authentication: RS256 JWT signed with the App's private key, exchanged for an installation token.
Needs PyJWT[crypto]. The App is installed on one repository only (spec: contents: write, pull_requests: write).
Neither the key nor any token is ever logged or shown in repr()."""
import os, time
from datetime import datetime
import jwt
from .github_client import GitHubClient, GitHubError, urllib_transport

TOKEN_REFRESH_MARGIN_S = 300   # refresh the installation token 5 minutes before it expires

class GitHubApp:
    def __init__(self, app_id, private_key_pem: str, repo: str, transport=urllib_transport, now=time.time):
        self.app_id, self.key, self.repo, self.transport, self.now = str(app_id), private_key_pem, repo, transport, now
        self._token, self._expires, self._installation = None, 0.0, None

    def __repr__(self):   # never show the key or the token
        return f"GitHubApp(app_id={self.app_id!r}, repo={self.repo!r})"

    def jwt(self) -> str:
        t = int(self.now())
        # iat 60 s in the past absorbs clock skew; exp - iat = 600 s, GitHub's maximum
        return jwt.encode({"iat": t - 60, "exp": t + 540, "iss": self.app_id}, self.key, algorithm="RS256")

    def installation_token(self) -> str:
        if self._token and self.now() < self._expires - TOKEN_REFRESH_MARGIN_S:
            return self._token
        as_app = GitHubClient(self.repo, self.jwt(), transport=self.transport)
        if self._installation is None:
            self._installation = as_app.call("GET", f"/repos/{self.repo}/installation")["id"]
        try:
            j = as_app.call("POST", f"/app/installations/{self._installation}/access_tokens", {})
        except GitHubError as e:
            # the App may have been reinstalled under a new installation id since we cached ours: forget it
            # and look it up again, once, rather than failing on a cached id that is simply stale
            if e.status != 404:
                raise
            self._installation = as_app.call("GET", f"/repos/{self.repo}/installation")["id"]
            j = as_app.call("POST", f"/app/installations/{self._installation}/access_tokens", {})
        self._token = j["token"]
        self._expires = datetime.fromisoformat(j["expires_at"].replace("Z", "+00:00")).timestamp()
        return self._token

    def client(self) -> GitHubClient:
        return GitHubClient(self.repo, self.installation_token, transport=self.transport)

def from_env(env=None):
    """A GitHubApp when GITHUB_APP_ID, GITHUB_APP_PRIVATE_KEY and GITHUB_REPO are all set, else None (archive disabled).
    The key may be given on one line with literal \\n sequences (common in secret stores)."""
    env = os.environ if env is None else env
    app_id, key, repo = env.get("GITHUB_APP_ID"), env.get("GITHUB_APP_PRIVATE_KEY"), env.get("GITHUB_REPO")
    if not (app_id and key and repo):
        return None
    return GitHubApp(app_id, key.replace("\\n", "\n"), repo)
