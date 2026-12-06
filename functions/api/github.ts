// Minimal GitHub REST v3 client with an injectable transport, and GitHub App authentication (RS256 JWT signed with
// the App's private key, exchanged for an installation token). The App is installed on one repository only.
// Neither the key nor any token is ever logged or shown in toString().
import { createPrivateKey, sign } from "node:crypto";

export const API = "https://api.github.com";
export const TOKEN_REFRESH_MARGIN_S = 300; // refresh the installation token 5 minutes before it expires

export type Json = any;
export type Transport = (method: string, url: string, body: Json | null, headers: Record<string, string>) => Promise<[number, Json]>;

export function fetchTransportWith(timeoutMs: number): Transport {
  return async (method, url, body, headers) => {
    const r = await fetch(url, { method, headers, body: body === null ? undefined : JSON.stringify(body), signal: AbortSignal.timeout(timeoutMs) });
    const raw = await r.text();
    if (!raw) return [r.status, null];
    try {
      return [r.status, JSON.parse(raw)];
    } catch {
      return [r.status, { message: raw.slice(0, 300) }];
    }
  };
}
export const fetchTransport: Transport = fetchTransportWith(60_000);

export class GitHubError extends Error {
  status: number;
  constructor(status: number, detail: unknown) {
    super(`GitHub ${status}: ${typeof detail === "string" ? detail : JSON.stringify(detail)}`);
    this.status = status;
  }
}

export class GitHubClient {
  repo: string;
  private token: string | (() => Promise<string> | string);
  transport: Transport;
  api: string;
  constructor(repo: string, token: string | (() => Promise<string> | string), transport: Transport = fetchTransport, api = API) {
    this.repo = repo; this.token = token; this.transport = transport; this.api = api;
  }

  toString(): string { // never show the token
    return `GitHubClient(repo=${JSON.stringify(this.repo)})`;
  }

  async headers(): Promise<Record<string, string>> {
    const tok = typeof this.token === "function" ? await this.token() : this.token;
    return { Authorization: `Bearer ${tok}`, Accept: "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28",
      "User-Agent": "kogaion-archive-bot", "Content-Type": "application/json" };
  }

  async call(method: string, path: string, body: Json | null = null, ok: readonly number[] = [200, 201, 202, 204]): Promise<Json> {
    const url = path.startsWith("http") ? path : `${this.api}${path}`;
    const [st, j] = await this.transport(method, url, body, await this.headers());
    if (!ok.includes(st)) throw new GitHubError(st, j && typeof j === "object" && "message" in j ? j.message : j);
    return j;
  }

  private r(path: string): string { return `/repos/${this.repo}${path}`; }

  async branchSha(branch: string): Promise<string> { return (await this.call("GET", this.r(`/git/ref/heads/${branch}`))).object.sha; }
  async commitTree(commitSha: string): Promise<string> { return (await this.call("GET", this.r(`/git/commits/${commitSha}`))).tree.sha; }

  async getFile(path: string, ref: string): Promise<Buffer | null> {
    let j: Json;
    try {
      j = await this.call("GET", this.r(`/contents/${path}?ref=${ref}`));
    } catch (e) {
      if (e instanceof GitHubError && e.status === 404) return null;
      throw e;
    }
    if (j.encoding === "base64" && j.content) return Buffer.from(j.content, "base64");
    const blob = await this.call("GET", this.r(`/git/blobs/${j.sha}`)); // files over 1 MB come back without content
    return Buffer.from(blob.content, "base64");
  }

  async createBlob(data: Uint8Array): Promise<string> {
    return (await this.call("POST", this.r("/git/blobs"), { content: Buffer.from(data).toString("base64"), encoding: "base64" })).sha;
  }
  async createTree(baseTree: string, entries: Json[]): Promise<string> { return (await this.call("POST", this.r("/git/trees"), { base_tree: baseTree, tree: entries })).sha; }
  async createCommit(message: string, tree: string, parent: string): Promise<string> {
    return (await this.call("POST", this.r("/git/commits"), { message, tree, parents: [parent] })).sha;
  }
  createBranch(name: string, sha: string): Promise<Json> { return this.call("POST", this.r("/git/refs"), { ref: `refs/heads/${name}`, sha }); }
  updateRef(name: string, sha: string, force = true): Promise<Json> { return this.call("PATCH", this.r(`/git/refs/heads/${name}`), { sha, force }); }
  createPull(title: string, head: string, base: string, body: string): Promise<Json> { return this.call("POST", this.r("/pulls"), { title, head, base, body }); }
  addLabels(number: number, labels: string[]): Promise<Json> { return this.call("POST", this.r(`/issues/${number}/labels`), { labels }); }
  listPulls(state = "open", head?: string): Promise<Json[]> {
    const q = `state=${state}&per_page=100` + (head ? `&head=${encodeURIComponent(head)}` : "");
    return this.call("GET", this.r(`/pulls?${q}`));
  }
  getPull(number: number): Promise<Json> { return this.call("GET", this.r(`/pulls/${number}`)); }
  checkRuns(sha: string): Promise<Json> { return this.call("GET", this.r(`/commits/${sha}/check-runs?per_page=100`)); }
}

const b64url = (b: Buffer | string) => Buffer.from(b).toString("base64url");

export class GitHubApp {
  appId: string;
  key: string;
  repo: string;
  transport: Transport;
  now: () => number;
  private token: string | null = null;
  private expires = 0;
  installation: number | null = null;

  constructor(appId: string | number, privateKeyPem: string, repo: string, transport: Transport = fetchTransport, now: () => number = () => Date.now() / 1000) {
    this.appId = String(appId); this.key = privateKeyPem; this.repo = repo; this.transport = transport; this.now = now;
  }

  toString(): string { // never show the key or the token
    return `GitHubApp(app_id=${JSON.stringify(this.appId)}, repo=${JSON.stringify(this.repo)})`;
  }

  jwt(): string {
    const t = Math.trunc(this.now());
    // iat 60 s in the past absorbs clock skew; exp - iat = 600 s, GitHub's maximum
    const header = b64url(JSON.stringify({ alg: "RS256", typ: "JWT" }));
    const payload = b64url(JSON.stringify({ iat: t - 60, exp: t + 540, iss: this.appId }));
    const data = `${header}.${payload}`;
    const sig = sign("sha256", Buffer.from(data), createPrivateKey(this.key)); // PKCS#1 (GitHub's download) or PKCS#8
    return `${data}.${b64url(sig)}`;
  }

  async installationToken(): Promise<string> {
    if (this.token && this.now() < this.expires - TOKEN_REFRESH_MARGIN_S) return this.token;
    const asApp = new GitHubClient(this.repo, this.jwt(), this.transport);
    if (this.installation === null) this.installation = (await asApp.call("GET", `/repos/${this.repo}/installation`)).id;
    let j: Json;
    try {
      j = await asApp.call("POST", `/app/installations/${this.installation}/access_tokens`, {});
    } catch (e) {
      // the App may have been reinstalled under a new installation id since we cached ours: forget it and look it
      // up again, once, rather than failing on a cached id that is simply stale
      if (!(e instanceof GitHubError) || e.status !== 404) throw e;
      this.installation = (await asApp.call("GET", `/repos/${this.repo}/installation`)).id;
      j = await asApp.call("POST", `/app/installations/${this.installation}/access_tokens`, {});
    }
    this.token = j.token;
    this.expires = Date.parse(j.expires_at) / 1000;
    return this.token!;
  }

  client(): GitHubClient {
    return new GitHubClient(this.repo, () => this.installationToken(), this.transport);
  }
}

/** A GitHubApp when GITHUB_APP_ID, GITHUB_APP_PRIVATE_KEY and GITHUB_REPO are all set, else null (archive disabled).
 *  The key may be given on one line with literal \n sequences (common in secret stores). */
export function appFromEnv(env: Record<string, string | undefined> = process.env): GitHubApp | null {
  const appId = env.GITHUB_APP_ID, key = env.GITHUB_APP_PRIVATE_KEY, repo = env.GITHUB_REPO;
  if (!(appId && key && repo)) return null;
  return new GitHubApp(appId, key.replace(/\\n/g, "\n"), repo);
}

// ---------------------------------------------------------------- GitHub user identity (leaderboard)

export interface GitHubUser { id: number; login: string; avatar_url: string }

/** Resolves a user's OAuth token (device flow, empty scope) to their GitHub identity. Throws GitHubError: 401 for a
 *  bad token, any other status when GitHub is unreachable or answers oddly. The token is used once and never kept. */
export interface GitHubUserLookup { user(token: string): Promise<GitHubUser> }

export const USER_LOOKUP_TIMEOUT_MS = 10_000;

export class GitHubUsers implements GitHubUserLookup {
  transport: Transport;
  api: string;
  constructor(transport: Transport = fetchTransportWith(USER_LOOKUP_TIMEOUT_MS), api = API) { this.transport = transport; this.api = api; }

  async user(token: string): Promise<GitHubUser> {
    let st: number, j: Json;
    try {
      [st, j] = await this.transport("GET", `${this.api}/user`, null, {
        Authorization: `Bearer ${token}`, Accept: "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "kogaion-shared-ledger" });
    } catch (e) {
      throw new GitHubError(502, e instanceof Error ? e.message : String(e));
    }
    if (st !== 200) throw new GitHubError(st, j && typeof j === "object" && "message" in j ? j.message : j);
    if (!j || typeof j.id !== "number" || typeof j.login !== "string") throw new GitHubError(502, "unexpected /user body");
    return { id: j.id, login: j.login, avatar_url: typeof j.avatar_url === "string" ? j.avatar_url : "" };
  }
}

/** Test double for the contract suite (KOGAION_GITHUB_USERS_STUB=1 on the plain server): "token:<id>:<login>". */
export class StubGitHubUsers implements GitHubUserLookup {
  async user(token: string): Promise<GitHubUser> {
    const m = /^token:(\d{1,15}):([A-Za-z0-9-]{1,39})$/.exec(token);
    if (!m) throw new GitHubError(401, "Bad credentials");
    return { id: Number(m[1]), login: m[2], avatar_url: `https://avatars.githubusercontent.com/u/${m[1]}?v=4` };
  }
}

export function githubUsersFromEnv(env: Record<string, string | undefined> = process.env): GitHubUserLookup {
  return env.KOGAION_GITHUB_USERS_STUB === "1" ? new StubGitHubUsers() : new GitHubUsers();
}
