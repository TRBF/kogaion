// The archive bot, end to end against a fake GitHub and a real Postgres (port of the reference suite tests/api/test_archive.py).
import { execFileSync, spawnSync } from "node:child_process";
import { generateKeyPairSync, verify } from "node:crypto";
import { existsSync, mkdirSync, writeFileSync } from "node:fs";
import { mkdtempSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join } from "node:path";
import { afterEach, beforeAll, beforeEach, describe, expect, it } from "vitest";
import {
  ARCHIVE_DUE_SQL, Archive, ArchiveError, MAX_ATTEMPTS, branchName, filterPayload, ledgerLine, openArchivePr, openOrFindPull, prBody, prMarker,
  runPending, runSafely, statusFor,
} from "../../functions/api/archive.ts";
import type { Db } from "../../functions/api/db.ts";
import { GitHubApp, GitHubClient, GitHubError, appFromEnv } from "../../functions/api/github.ts";
import type { Json, Transport } from "../../functions/api/github.ts";
import { manifest, mkLab, openDb, problem, req, testApp, truncate } from "./helpers.ts";
import type { Lab, TestApp } from "./helpers.ts";
import { tgz, tgzFiles } from "./tar.ts";

const ROOT = join(dirname(new URL(import.meta.url).pathname), "..", "..");
const PAYLOAD = tgzFiles({ "lean/Foo.lean": "import Mathlib\ntheorem Foo.t : True := trivial\n", "writeup.tex": "\\documentclass{article}",
  "verification.md": "# v\n", "bin/evil.so": Buffer.from([0x7f, 0x45, 0x4c, 0x46]), "notes.exe": "MZ" });

/** In-memory GitHub REST stand-in for exactly the calls the archive bot makes. */
class FakeGitHub {
  files: Record<string, Buffer>;
  blobs: Record<string, Buffer> = {};
  trees: Record<string, Json> = {};
  commits: Record<string, Json> = {};
  refs: Record<string, string> = { main: "base0" };
  pulls: Json[] = [];
  labels: Record<number, string[]> = {};
  calls: [string, string, Json][] = [];
  failOn: string | null;
  constructor(files: Record<string, Buffer | string> = {}, failOn: string | null = null) {
    this.files = { "ledger.jsonl": Buffer.from('{"slug": "old", "status": "OPEN"}\n') };
    for (const [k, v] of Object.entries(files)) this.files[k] = Buffer.from(v);
    this.failOn = failOn;
  }
  transport: Transport = async (method, url, body, headers) => this.handle(method, url, body, headers);
  async handle(method: string, url: string, body: Json, headers: Record<string, string>): Promise<[number, Json]> {
    this.calls.push([method, url, body]);
    const path = url.split("api.github.com", 2)[1];
    expect(headers.Authorization.startsWith("Bearer ")).toBe(true);
    expect(headers["User-Agent"]).toBeTruthy();
    if (this.failOn && path.includes(this.failOn)) return [502, { message: "boom" }];
    if (method === "GET" && path.includes("/git/ref/heads/main")) return [200, { object: { sha: this.refs.main } }];
    if (method === "GET" && path.includes("/git/commits/")) return [200, { tree: { sha: "tree0" } }];
    if (method === "GET" && path.includes("/contents/")) {
      const p = path.split("/contents/", 2)[1].split("?")[0];
      if (!(p in this.files)) return [404, { message: "Not Found" }];
      return [200, { encoding: "base64", content: this.files[p].toString("base64"), sha: "fsha" }];
    }
    if (method === "POST" && path.endsWith("/git/blobs")) {
      const sha = `blob${Object.keys(this.blobs).length}`;
      this.blobs[sha] = Buffer.from(body.content, "base64");
      return [201, { sha }];
    }
    if (method === "POST" && path.endsWith("/git/trees")) { this.trees.tree1 = body; return [201, { sha: "tree1" }]; }
    if (method === "POST" && path.endsWith("/git/commits")) { this.commits.c1 = body; return [201, { sha: "c1" }]; }
    if (method === "POST" && path.endsWith("/git/refs")) { this.refs[body.ref] = body.sha; return [201, { ref: body.ref }]; }
    if (method === "POST" && path.endsWith("/pulls")) { this.pulls.push(body); return [201, { number: 7, html_url: "https://github.com/o/r/pull/7" }]; }
    if (method === "POST" && path.includes("/issues/7/labels")) { this.labels[7] = body.labels; return [200, []]; }
    return [500, { message: `unexpected ${method} ${path}` }];
  }
  treePaths(): Set<string> { return new Set(this.trees.tree1.tree.map((e: Json) => e.path)); }
  blobFor(path: string): Buffer {
    const sha = this.trees.tree1.tree.find((e: Json) => e.path === path).sha;
    return this.blobs[sha];
  }
  client(): GitHubClient { return new GitHubClient("o/r", "tok", this.transport); }
}

let db: Db;
let lab: Lab, lab2: Lab, maintainer: Lab, worker: Lab;

beforeAll(async () => { db = await openDb(); });
beforeEach(async () => {
  lab = await mkLab(db, "lab-one", "lab"); lab2 = await mkLab(db, "lab-two", "lab");
  maintainer = await mkLab(db, "maint", "maintainer"); worker = await mkLab(db, "worker", "worker");
});
afterEach(async () => { await truncate(db); });

async function acceptedSubmission(app: TestApp, who: Lab, kind: "lean" | "informal" = "lean", payload: Buffer = PAYLOAD, pid?: string): Promise<[string, string]> {
  pid = pid ?? (await problem(app, who));
  const r = await req(app, "POST", "/submissions", {
    query: { problem_id: pid, kind, claimed_status: "SOLVED_FORMAL", summary: "proof of Foo.t" },
    headers: { ...who.headers, "X-Manifest": manifest({ theorems: kind === "lean" ? ["Foo.t"] : [] }), "Content-Type": "application/gzip" }, body: payload,
  });
  const sid = (await r.json()).submission_id as string;
  if (kind === "lean") {
    const job = await (await req(app, "POST", "/worker/lease", { headers: worker.headers })).json();
    await req(app, "POST", "/worker/verdict", { headers: worker.headers, json: { id: sid, lease_token: job.lease_token, build_verdict: "pass",
      toolchain: "leanprover/lean4:v4.37.0-rc1 / mathlib abc", checked_statement: "Foo.t : True", axioms: ["propext"], log: "ok" } });
  }
  await req(app, "POST", `/submissions/${sid}/review`, { headers: maintainer.headers, json: { gate: "fidelity", verdict: "pass", report: "matches the source" } });
  return [pid, sid];
}

const review = (app: TestApp, sid: string, body: Json) => req(app, "POST", `/submissions/${sid}/review`, { headers: maintainer.headers, json: body });

describe("units", () => {
  it("filter_payload and ledger_line", () => {
    const files = filterPayload(PAYLOAD, "p1");
    expect(new Set(Object.keys(files))).toEqual(new Set(["lean/Foo.lean", "writeup.tex", "verification.md"]));
    expect(() => filterPayload(tgzFiles({ "big.txt": Buffer.alloc(2 * 1024 * 1024 + 1, "x") }), "p1")).toThrow(/exceeds/);
    const base = { id: "11111111-2222-3333-4444-555555555555", lab_id: "aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee", kind: "lean", summary: "s", manifest: { theorems: ["Foo.t"] },
      build_verdict: "pass", toolchain: "t", axioms: ["propext"], fidelity_verdict: "pass", novelty_verdict: "new", accepted_at: "x" };
    const prob = { canonical_slug: "p1", title: "P" };
    expect(statusFor(base)).toBe("SOLVED_FORMAL");
    expect(statusFor({ ...base, novelty_verdict: "known" })).toBe("KNOWN_RESULT");
    expect(statusFor({ ...base, fidelity_verdict: "partial" })).toBe("PARTIAL");
    expect(statusFor({ ...base, kind: "informal", accepted_at: null })).toBe("UNVERIFIED");
    const line = ledgerLine(base, prob);
    expect(line.submitted_by).toBe("lab-aaaaaa"); expect(line.lean).toBe("yes"); expect(line.submission_id).toBe(base.id); expect(line.novelty).toBe("new");
    for (const k of ["slug", "status", "result_summary", "verification_level", "lean", "novelty", "submitted_by", "submission_id", "t"]) expect(line).toHaveProperty(k);
    expect(line.verification_level).toContain("axioms ['propext']");
    expect(ledgerLine({ ...base, fidelity_verdict: "partial" }, prob).lean).toBe("partial");
  });

  it("filter_payload security rules", () => {
    for (const bad of [
      tgz([{ name: "a.md", kind: "sym", target: "/etc/passwd" }]),
      tgz([{ name: "a.md", data: "x" }, { name: "b.md", kind: "hard", target: "a.md" }]),
      tgz([{ name: "../x.md", data: "x" }]),
      tgz([{ name: "problems/other/x.md", data: "x" }]),
      tgz([{ name: "/abs.md", data: "x" }]),
    ]) expect(() => filterPayload(bad, "p1")).toThrow(ArchiveError);
    const files = filterPayload(tgz([{ name: "problems/p1/a.md", data: "a" }, { name: "problems/p1/sub/b.LEAN", data: "b" }, { name: "c.sage", data: "c" },
      { name: "statement.md", data: "forged" }, { name: "verification-shared.md", data: "forged" }, { name: "review/fidelity.md", data: "forged" },
      { name: "data.bin", data: Buffer.from([0]) }]), "p1");
    expect(Object.fromEntries(Object.entries(files).map(([k, v]) => [k, v.toString()]))).toEqual({ "a.md": "a", "c.sage": "c" });
    expect(Object.keys(filterPayload(tgzFiles({ "a.txt": Buffer.alloc(2 * 1024 * 1024, "x") }), "p1"))).toEqual(["a.txt"]); // exactly 2 MiB is allowed
    expect(() => filterPayload(tgzFiles({ "a.txt": Buffer.alloc(1024 * 1024, "x"), "b.md": Buffer.alloc(1024 * 1024 + 1, "y") }), "p1")).toThrow(/exceeds/);
  });

  it("filter_payload drops reserved paths case-insensitively", () => {
    const files = filterPayload(tgz([{ name: "Statement.MD", data: "forged" }, { name: "Verification-Shared.md", data: "forged" },
      { name: "REVIEW/fidelity.md", data: "forged" }, { name: "Review/x.md", data: "forged" }, { name: "ok.md", data: "real" }]), "p1");
    expect(Object.keys(files)).toEqual(["ok.md"]);
  });

  it("pr_body flattens the untrusted summary and fences the statement", () => {
    const sub = { id: "11111111-2222-3333-4444-555555555555", lab_id: "aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee", kind: "lean",
      summary: "line one\n\n# Heading @alice <img src=x> ```\n[click](http://evil)", manifest: { theorems: ["Foo.t"] },
      build_verdict: "pass", toolchain: "t", axioms: [], fidelity_verdict: "pass", novelty_verdict: "new",
      accepted_at: "x", checked_statement: "Foo.t : True\n```\n@bob injected" };
    const prob = { canonical_slug: "p1", title: "P", source_citation: "S" };
    const body = prBody(sub, prob, { "problems/p1/a.md": Buffer.from("a") }, ledgerLine(sub, prob));
    expect(body.toLowerCase()).toContain("untrusted");
    const lines = body.split("\n");
    const line = lines.find((l) => l.includes("Heading"))!;
    expect(line).toContain("line one"); expect(line).toContain("[click]");
    expect(lines.some((l) => l.startsWith("# Heading"))).toBe(false);
    expect(line.split("`").length - 1).toBe(2); expect(line.trimEnd().endsWith("`")).toBe(true);
    expect(body.replace(line, "")).not.toContain("@alice");
    const fenceLine = lines.find((l) => l.startsWith("````"))!;
    expect(fenceLine.replace(/lean$/, "").replace(/`/g, "")).toBe(""); expect(fenceLine.replace(/lean$/, "").length).toBeGreaterThanOrEqual(4);
    expect(lines[0]).toBe(prMarker(sub.id));
    expect(prMarker(sub.id)).toBe("<!-- kogaion-archive submission 11111111-2222-3333-4444-555555555555 -->");
  });

  it("open_or_find_pull: only the bot-authored marker on the first line adopts an existing PR", async () => {
    const sid = "11111111-2222-3333-4444-555555555555", other = "99999999-9999-9999-9999-999999999999";
    const fake = (body: string) => ({
      repo: "o/r",
      async createPull() { throw new GitHubError(422, "A pull request already exists"); },
      async listPulls() { return [{ number: 7, html_url: "https://github.com/o/r/pull/7", head: { ref: "bot/p1-abc123" }, body }]; },
    });
    const spoofed = `${prMarker(other)}\n\nSome submitter text that happens to mention submission \`${sid}\` right here.`;
    await expect(openOrFindPull(fake(spoofed), "bot/p1-abc123", "title", "body", sid)).rejects.toThrow(/branch name collision/);
    const good = `${prMarker(sid)}\n\nAutomated archive PR for shared-ledger submission \`${sid}\` (lean) by \`lab-aaaaaa\`.`;
    expect(await openOrFindPull(fake(good), "bot/p1-abc123", "title", "body", sid)).toEqual({ number: 7, html_url: "https://github.com/o/r/pull/7", head: { ref: "bot/p1-abc123" }, body: good });
  });
});

describe("GitHub App", () => {
  function rsaPem() {
    const { privateKey, publicKey } = generateKeyPairSync("rsa", { modulusLength: 2048 });
    return { pem: privateKey.export({ type: "pkcs1", format: "pem" }) as string, pub: publicKey };
  }
  function decode(jwt: string, pub: any) {
    const [h, p, s] = jwt.split(".");
    expect(verify("sha256", Buffer.from(`${h}.${p}`), pub, Buffer.from(s, "base64url"))).toBe(true);
    return { header: JSON.parse(Buffer.from(h, "base64url").toString()), claims: JSON.parse(Buffer.from(p, "base64url").toString()) };
  }

  it("jwt and installation token", async () => {
    const { pem, pub } = rsaPem();
    const calls: [string, string, string][] = [];
    const t: Transport = async (method, url, _body, headers) => {
      calls.push([method, url, headers.Authorization]);
      if (url.endsWith("/repos/o/r/installation")) return [200, { id: 42 }];
      if (url.endsWith("/app/installations/42/access_tokens")) return [201, { token: "ghs_x", expires_at: "2099-01-01T00:00:00Z" }];
      return [500, {}];
    };
    const app = new GitHubApp("123", pem, "o/r", t, () => 1_700_000_000);
    const { header, claims } = decode(app.jwt(), pub);
    expect(header.alg).toBe("RS256"); expect(claims.iss).toBe("123"); expect(claims.exp - claims.iat).toBe(600);
    expect(await app.installationToken()).toBe("ghs_x"); expect(await app.installationToken()).toBe("ghs_x"); expect(calls.length).toBe(2);
    expect((await app.client().headers()).Authorization).toBe("Bearer ghs_x");
    expect(appFromEnv({})).toBeNull();
    expect(appFromEnv({ GITHUB_APP_ID: "1", GITHUB_APP_PRIVATE_KEY: pem.replace(/\n/g, "\\n"), GITHUB_REPO: "o/r" })!.key).toBe(pem);
    expect(appFromEnv({ GITHUB_APP_ID: "1", GITHUB_REPO: "o/r" })).toBeNull();
    expect(appFromEnv({ GITHUB_APP_ID: "1", GITHUB_APP_PRIVATE_KEY: pem })).toBeNull();
    expect(String(app)).not.toContain("PRIVATE KEY"); expect(String(app)).not.toContain("ghs_"); expect(String(app.client())).not.toContain("ghs_");
  });

  it("claims, installation discovery once, token refresh inside the margin", async () => {
    const { pem, pub } = rsaPem();
    const clock = { t: 1_700_000_000 };
    const calls: [string, string][] = [];
    const t: Transport = async (method, url) => {
      calls.push([method, url]);
      expect(url).toContain("api.github.com");
      if (method === "GET" && url.endsWith("/repos/o/r/installation")) return [200, { id: 42 }];
      if (method === "POST" && url.endsWith("/app/installations/42/access_tokens")) {
        const n = calls.filter((c) => c[1].endsWith("access_tokens")).length;
        return [201, { token: `ghs_${n}`, expires_at: "2023-11-14T23:13:20Z" }]; // = 1_700_003_600
      }
      return [500, {}];
    };
    const app = new GitHubApp(123, pem, "o/r", t, () => clock.t);
    const { claims } = decode(app.jwt(), pub);
    expect(claims.iss).toBe("123"); expect(claims.iat).toBe(clock.t - 60); expect(claims.exp - clock.t).toBeGreaterThan(0); expect(claims.exp - clock.t).toBeLessThanOrEqual(600);
    expect(await app.installationToken()).toBe("ghs_1");
    expect(calls[0]).toEqual(["GET", "https://api.github.com/repos/o/r/installation"]);
    clock.t = 1_700_003_600 - 301; expect(await app.installationToken()).toBe("ghs_1");
    clock.t = 1_700_003_600 - 299; expect(await app.installationToken()).toBe("ghs_2");
    expect(calls.filter((c) => c[1].endsWith("/installation")).length).toBe(1);
  });

  it("a stale installation id is rediscovered after a 404, once", async () => {
    const { pem } = rsaPem();
    const calls: [string, string][] = [];
    const t: Transport = async (method, url) => {
      calls.push([method, url]);
      if (method === "GET" && url.endsWith("/repos/o/r/installation")) return [200, { id: calls.filter((c) => c[1].endsWith("/installation")).length === 1 ? 42 : 99 }];
      if (method === "POST" && url.endsWith("/app/installations/42/access_tokens")) return [404, { message: "Not Found" }];
      if (method === "POST" && url.endsWith("/app/installations/99/access_tokens")) return [201, { token: "ghs_fresh", expires_at: "2099-01-01T00:00:00Z" }];
      return [500, {}];
    };
    const app = new GitHubApp("123", pem, "o/r", t, () => 1_700_000_000);
    expect(await app.installationToken()).toBe("ghs_fresh");
    expect(calls.map((c) => c[1].split("/").slice(-2))).toEqual([["r", "installation"], ["42", "access_tokens"], ["r", "installation"], ["99", "access_tokens"]]);
    expect(app.installation).toBe(99);
    const still404: Transport = async (method, url) => {
      if (method === "GET" && url.endsWith("/repos/o/r/installation")) return [200, { id: 42 }];
      if (method === "POST" && url.endsWith("/access_tokens")) return [404, { message: "Not Found" }];
      return [500, {}];
    };
    await expect(new GitHubApp("123", pem, "o/r", still404, () => 1_700_000_000).installationToken()).rejects.toThrow(GitHubError);
  });
});

describe("archive flow", () => {
  it("the review completing the third gate opens the PR", async () => {
    const gh = new FakeGitHub(); const app = testApp(db, gh);
    const [, sid] = await acceptedSubmission(app, lab);
    const r = await review(app, sid, { gate: "novelty", verdict: "new", report: "nothing found" });
    expect((await r.json()).accepted).toBe(true);
    await app.drain();
    const d = await (await req(app, "GET", `/submissions/${sid}`, { headers: lab.headers })).json();
    expect(d.archive_state).toBe("opened"); expect(d.archive_pr).toBe("https://github.com/o/r/pull/7");
    const id6 = sid.replace(/-/g, "").slice(0, 6);
    expect(gh.refs[`refs/heads/bot/p1-${id6}`]).toBeTruthy(); expect(gh.labels[7]).toEqual(["bot"]);
    const d6 = `problems/p1/submissions/${id6}`;
    expect(gh.treePaths()).toEqual(new Set([`${d6}/lean/Foo.lean`, `${d6}/writeup.tex`, `${d6}/verification.md`, `${d6}/review/fidelity.md`,
      `${d6}/review/novelty.md`, `${d6}/verification-shared.md`, "problems/p1/statement.md", "problems/p1/writeup.tex", "problems/p1/verification-shared.md", "ledger.jsonl"]));
    const ledger = gh.blobFor("ledger.jsonl").toString().split("\n").filter(Boolean);
    expect(ledger[0]).toBe('{"slug": "old", "status": "OPEN"}'); expect(ledger.length).toBe(2);
    const rec = JSON.parse(ledger[1]);
    expect(rec.status).toBe("SOLVED_FORMAL"); expect(rec.submission_id).toBe(sid); expect(rec.submitted_by).toBe(`lab-${lab.id.replace(/-/g, "").slice(0, 6)}`); expect(rec.slug).toBe("p1");
    expect(gh.pulls[0].body).toContain("Foo.t : True"); expect(gh.pulls[0].base).toBe("main"); expect(gh.pulls[0].head).toBe(`bot/p1-${id6}`);
    expect(gh.blobFor(`${d6}/review/fidelity.md`).toString()).toContain("matches the source");
    expect(gh.blobFor(`${d6}/verification-shared.md`).toString()).toContain("Foo.t : True");
    expect(gh.blobFor("problems/p1/writeup.tex")).toEqual(gh.blobFor(`${d6}/writeup.tex`));
    expect(gh.blobFor("problems/p1/verification-shared.md").toString()).toContain(`submissions/${id6}/verification-shared.md`);
    expect(gh.pulls[0].body).toContain(`\`${d6}/lean/Foo.lean\``);
  });

  it("statement.md is not rewritten when present on main", async () => {
    const gh = new FakeGitHub({ "problems/p1/statement.md": "# existing\n" }); const app = testApp(db, gh);
    const [, sid] = await acceptedSubmission(app, lab);
    await review(app, sid, { gate: "novelty", verdict: "new", report: "r" }); await app.drain();
    expect(gh.treePaths().has("problems/p1/statement.md")).toBe(false);
  });

  it("a second submission for a slug adds only its own directory", async () => {
    const gh = new FakeGitHub(Object.fromEntries(["statement.md", "writeup.tex", "verification-shared.md"].map((f) => [`problems/p1/${f}`, "already on main\n"])));
    const app = testApp(db, gh);
    const [, sid] = await acceptedSubmission(app, lab);
    await review(app, sid, { gate: "novelty", verdict: "new", report: "r" }); await app.drain();
    const id6 = sid.replace(/-/g, "").slice(0, 6);
    const rest = [...gh.treePaths()].filter((p) => p !== "ledger.jsonl");
    expect(rest.length).toBeGreaterThan(0); expect(rest.every((p) => p.startsWith(`problems/p1/submissions/${id6}/`))).toBe(true);
  });

  it("a submission directory already on main is refused", async () => {
    const app = testApp(db);
    const [, sid] = await acceptedSubmission(app, lab);
    await review(app, sid, { gate: "novelty", verdict: "new", report: "r" });
    const id6 = sid.replace(/-/g, "").slice(0, 6);
    const g = new FakeGitHub({ [`problems/p1/submissions/${id6}/verification-shared.md`]: "another submission's record\n" });
    expect(await runPending(db, g.client())).toEqual([[sid, "failed: submission directory collision"]]);
    expect(JSON.stringify(g.calls)).not.toContain("trees");
  });

  it("informal submissions get a PR labelled informal and an UNVERIFIED ledger line", async () => {
    const gh = new FakeGitHub(); const app = testApp(db, gh);
    const [, sid] = await acceptedSubmission(app, lab, "informal", tgzFiles({ "writeup.tex": "x", "verification.md": "v" }));
    await review(app, sid, { gate: "novelty", verdict: "new", report: "r" }); await app.drain();
    expect(gh.labels[7]).toEqual(["bot", "informal"]);
    expect(JSON.parse(gh.blobFor("ledger.jsonl").toString().split("\n")[1]).status).toBe("UNVERIFIED");
    expect(gh.pulls[0].body).toContain("never auto-merged");
  });

  it("a failed archive is retried from /health and capped at MAX_ATTEMPTS", async () => {
    const app = testApp(db);
    const [, sid] = await acceptedSubmission(app, lab);
    await review(app, sid, { gate: "novelty", verdict: "new", report: "r" });
    expect((await (await req(app, "GET", "/health")).json()).archive_pending).toBe(1); // no GitHub app configured: stays pending
    const broken = new FakeGitHub({}, "/git/blobs").client();
    for (let i = 0; i < MAX_ATTEMPTS; i++) {
      const out = await runPending(db, broken);
      expect(out.length).toBe(1); expect(out[0][1].startsWith("failed")).toBe(true);
      await db.exec("UPDATE submissions SET archive_at=now() - interval '1 hour' WHERE id=$1", [sid]); // past the backoff
    }
    const row = (await db.one("SELECT archive_state, archive_attempts, archive_error FROM submissions WHERE id=$1", [sid]))!;
    expect(row.archive_state).toBe("failed"); expect(row.archive_attempts).toBe(MAX_ATTEMPTS); expect(row.archive_error).toContain("502");
    expect(await runPending(db, broken)).toEqual([]);
    expect((await (await req(app, "GET", "/health")).json()).archive_pending).toBe(0);
    await db.exec("UPDATE submissions SET archive_attempts=0 WHERE id=$1", [sid]);
    const ok = await runPending(db, new FakeGitHub().client());
    expect(ok[0][1].startsWith("https://")).toBe(true);
    expect((await db.one("SELECT archive_state FROM submissions WHERE id=$1", [sid]))!.archive_state).toBe("opened");
  });

  it("a fresh failed row inside its backoff is not retried", async () => {
    const app = testApp(db);
    const [, sid] = await acceptedSubmission(app, lab);
    await review(app, sid, { gate: "novelty", verdict: "new", report: "r" });
    const broken = new FakeGitHub({}, "/git/blobs").client();
    expect((await runPending(db, broken))[0][1].startsWith("failed")).toBe(true);
    expect((await db.one("SELECT archive_attempts FROM submissions WHERE id=$1", [sid]))!.archive_attempts).toBe(1);
    expect((await (await req(app, "GET", "/health")).json()).archive_pending).toBe(0);
    expect(await runPending(db, broken)).toEqual([]);
  });

  it("the ledger line written to the PR is pure ASCII JSON", async () => {
    const gh = new FakeGitHub(); const app = testApp(db, gh);
    const pid = await problem(app, lab);
    const summary = "line one line two\u0085done";
    const r = await req(app, "POST", "/submissions", { query: { problem_id: pid, kind: "informal", claimed_status: "SOLVED_INFORMAL", summary },
      headers: { ...lab.headers, "X-Manifest": manifest({ theorems: [] }), "Content-Type": "application/gzip" }, body: tgzFiles({ "writeup.tex": "x", "verification.md": "v" }) });
    const sid = (await r.json()).submission_id;
    for (const [gate, v] of [["fidelity", "pass"], ["novelty", "new"]]) await review(app, sid, { gate, verdict: v, report: "r" });
    await app.drain();
    const bytes = gh.blobFor("ledger.jsonl");
    const added = bytes.toString().split("\n")[1];
    expect(bytes.includes(Buffer.from(" "))).toBe(false); expect(bytes.includes(Buffer.from("\u0085"))).toBe(false);
    expect(bytes.every((b) => b < 128)).toBe(true);
    expect(JSON.parse(added).submission_id).toBe(sid);
  });

  it("open_archive_pr is idempotent once opened", async () => {
    const gh = new FakeGitHub(); const app = testApp(db, gh);
    const [, sid] = await acceptedSubmission(app, lab);
    await review(app, sid, { gate: "novelty", verdict: "new", report: "r" }); await app.drain();
    expect(gh.pulls.length).toBe(1);
    const other = new FakeGitHub();
    expect(await openArchivePr(db, other.client(), sid)).toBe("https://github.com/o/r/pull/7");
    expect(other.calls).toEqual([]);
    expect(await runPending(db, other.client())).toEqual([]); expect(other.calls).toEqual([]);
    await review(app, sid, { gate: "novelty", verdict: "new", report: "r2" }); await app.drain();
    expect(gh.pulls.length).toBe(1);
  });

  it("a stale 'opening' row is retried after ten minutes, reusing the branch and the PR", async () => {
    const app = testApp(db);
    const [, sid] = await acceptedSubmission(app, lab);
    await review(app, sid, { gate: "novelty", verdict: "new", report: "r" });
    await db.exec("UPDATE submissions SET archive_state='opening', archive_attempts=1, archive_at=now() - interval '1 minute' WHERE id=$1", [sid]);
    expect(await runPending(db, new FakeGitHub().client())).toEqual([]); // a live attempt is left alone
    await db.exec("UPDATE submissions SET archive_at=now() - interval '11 minutes' WHERE id=$1", [sid]);
    class Crashed extends FakeGitHub {
      patched: [string, Json] | null = null; listed = "";
      async handle(method: string, url: string, body: Json, headers: Record<string, string>): Promise<[number, Json]> {
        const path = url.split("api.github.com", 2)[1];
        if (method === "POST" && path.endsWith("/git/refs")) { this.calls.push([method, url, body]); return [422, { message: "Reference already exists" }]; }
        if (method === "GET" && path.includes(`/git/ref/heads/${branchName("p1", sid)}`)) { this.calls.push([method, url, body]); return [200, { object: { sha: "crashed-sha" } }]; }
        if (method === "GET" && path.includes("/git/commits/crashed-sha")) { this.calls.push([method, url, body]); return [200, { message: `earlier attempt\n\nsubmission ${sid}\n` }]; }
        if (method === "PATCH" && path.includes("/git/refs/heads/bot/")) { this.calls.push([method, url, body]); this.patched = [path, body]; return [200, {}]; }
        if (method === "POST" && path.endsWith("/pulls")) { this.calls.push([method, url, body]); return [422, { message: "A pull request already exists" }]; }
        if (method === "GET" && path.includes("/pulls?")) {
          this.calls.push([method, url, body]); this.listed = path;
          return [200, [{ number: 7, html_url: "https://github.com/o/r/pull/7", head: { ref: branchName("p1", sid) },
            body: `${prMarker(sid)}\n\nAutomated archive PR for shared-ledger submission \`${sid}\` (lean) ...` }]];
        }
        return super.handle(method, url, body, headers);
      }
    }
    const g = new Crashed();
    expect(await runPending(db, g.client())).toEqual([[sid, "https://github.com/o/r/pull/7"]]);
    expect(g.patched![1].force).toBe(true); expect(g.patched![0].endsWith(`/git/refs/heads/${branchName("p1", sid)}`)).toBe(true);
    expect(g.listed.includes("head=o%3A") || g.listed.includes("head=o:")).toBe(true);
    const row = (await db.one("SELECT archive_state, archive_attempts, archive_pr FROM submissions WHERE id=$1", [sid]))!;
    expect(row.archive_state).toBe("opened"); expect(row.archive_attempts).toBe(2); expect(g.labels[7]).toEqual(["bot"]);
  });

  it("a branch name collision with a different submission is refused", async () => {
    const app = testApp(db);
    const [, sid] = await acceptedSubmission(app, lab);
    await review(app, sid, { gate: "novelty", verdict: "new", report: "r" });
    const otherSid = "99999999-9999-9999-9999-999999999999";
    class Collision extends FakeGitHub {
      async handle(method: string, url: string, body: Json, headers: Record<string, string>): Promise<[number, Json]> {
        const path = url.split("api.github.com", 2)[1];
        if (method === "POST" && path.endsWith("/git/refs")) { this.calls.push([method, url, body]); return [422, { message: "Reference already exists" }]; }
        if (method === "GET" && path.includes(`/git/ref/heads/${branchName("p1", sid)}`)) { this.calls.push([method, url, body]); return [200, { object: { sha: "other-sha" } }]; }
        if (method === "GET" && path.includes("/git/commits/other-sha")) {
          this.calls.push([method, url, body]);
          return [200, { message: `archive: other-problem (SOLVED_FORMAL) from lab-aaaaaa\n\nsubmission ${otherSid}\n` }];
        }
        return super.handle(method, url, body, headers);
      }
    }
    const g = new Collision();
    expect(await runPending(db, g.client())).toEqual([[sid, "failed: branch name collision"]]);
    expect(g.calls.some((c) => c[0] === "PATCH")).toBe(false); expect(g.calls.some((c) => c[1].endsWith("/pulls"))).toBe(false);
    const row = (await db.one("SELECT archive_state, archive_error FROM submissions WHERE id=$1", [sid]))!;
    expect(row.archive_state).toBe("failed"); expect(row.archive_error).toBe("branch name collision");
  });

  it("acceptance on the worker verdict path opens the PR", async () => {
    const gh = new FakeGitHub(); const app = testApp(db, gh);
    const pid = await problem(app, lab);
    const sid = (await (await req(app, "POST", "/submissions", { query: { problem_id: pid, kind: "lean", claimed_status: "SOLVED_FORMAL", summary: "s" },
      headers: { ...lab.headers, "X-Manifest": manifest({ theorems: ["Foo.t"] }), "Content-Type": "application/gzip" }, body: PAYLOAD })).json()).submission_id;
    await review(app, sid, { gate: "fidelity", verdict: "pass", report: "ok" });
    await review(app, sid, { gate: "novelty", verdict: "new", report: "ok" });
    expect((await db.one("SELECT archive_state FROM submissions WHERE id=$1", [sid]))!.archive_state).toBeNull(); expect(gh.pulls).toEqual([]);
    const job = await (await req(app, "POST", "/worker/lease", { headers: worker.headers })).json();
    const r = await req(app, "POST", "/worker/verdict", { headers: worker.headers, json: { id: sid, lease_token: job.lease_token, build_verdict: "pass", toolchain: "t",
      checked_statement: "Foo.t : True", axioms: [], log: "ok" } });
    expect((await r.json()).accepted).toBe(true);
    await app.drain();
    const row = (await db.one("SELECT archive_state, archive_pr FROM submissions WHERE id=$1", [sid]))!;
    expect(row.archive_state).toBe("opened"); expect(row.archive_pr).toBe("https://github.com/o/r/pull/7"); expect(gh.pulls.length).toBe(1);
  });

  it("the worker verdict path without a GitHub App leaves the row pending", async () => {
    const app = testApp(db);
    const pid = await problem(app, lab);
    const sid = (await (await req(app, "POST", "/submissions", { query: { problem_id: pid, kind: "lean", claimed_status: "SOLVED_FORMAL", summary: "s" },
      headers: { ...lab.headers, "X-Manifest": manifest({ theorems: ["Foo.t"] }), "Content-Type": "application/gzip" }, body: PAYLOAD })).json()).submission_id;
    for (const [gate, v] of [["fidelity", "pass"], ["novelty", "new"]]) await review(app, sid, { gate, verdict: v, report: "ok" });
    const job = await (await req(app, "POST", "/worker/lease", { headers: worker.headers })).json();
    await req(app, "POST", "/worker/verdict", { headers: worker.headers, json: { id: sid, lease_token: job.lease_token, build_verdict: "pass", toolchain: "t",
      checked_statement: "Foo.t : True", axioms: [], log: "ok" } });
    await app.drain();
    expect((await db.one("SELECT archive_state FROM submissions WHERE id=$1", [sid]))!.archive_state).toBe("pending");
  });

  it("the ledger is appended even without a trailing newline", async () => {
    const gh = new FakeGitHub({ "ledger.jsonl": '{"slug": "a"}\n{"slug": "b"}' }); const app = testApp(db, gh);
    const [, sid] = await acceptedSubmission(app, lab);
    await review(app, sid, { gate: "novelty", verdict: "new", report: "r" }); await app.drain();
    const lines = gh.blobFor("ledger.jsonl").toString().split("\n");
    expect(lines.slice(0, 2)).toEqual(['{"slug": "a"}', '{"slug": "b"}']); expect(JSON.parse(lines[2]).submission_id).toBe(sid); expect(lines[3]).toBe(""); expect(lines.length).toBe(4);
  });

  it("the background task never rejects and never logs secrets", async () => {
    const warnings: string[] = [];
    const orig = console.warn; console.warn = (...a: unknown[]) => { warnings.push(a.map(String).join(" ")); };
    try {
      const none = new Archive(null, () => {});
      expect(none.schedule(db)).toBe(false);
      const boomApp = { client(): GitHubClient { throw new Error("cannot mint token ghs_SECRET"); } };
      const boomDb = { one: async () => { throw new Error("db down"); }, exec: async () => { throw new Error("db down"); } } as unknown as Db;
      await runSafely(db, boomApp);
      await runSafely(boomDb, new FakeGitHub());
      const tasks: Promise<unknown>[] = [];
      expect(new Archive(boomApp, (p) => { tasks.push(p); }).schedule(db)).toBe(true);
      await Promise.all(tasks);
    } finally { console.warn = orig; }
    expect(warnings.join("\n")).not.toContain("ghs_SECRET");
  });

  it("a failure records the error without the token", async () => {
    const app = testApp(db);
    const [, sid] = await acceptedSubmission(app, lab);
    await review(app, sid, { gate: "novelty", verdict: "new", report: "r" });
    await runPending(db, new GitHubClient("o/r", "ghs_TOPSECRET", new FakeGitHub({}, "/pulls").transport));
    const row = (await db.one("SELECT archive_state, archive_attempts, archive_error FROM submissions WHERE id=$1", [sid]))!;
    expect(row.archive_state).toBe("failed"); expect(row.archive_attempts).toBe(1); expect(row.archive_error).toContain("502"); expect(row.archive_error).not.toContain("ghs_");
  });

  it("the due-row SQL fragment is the one the health probe and the retry loop share", () => {
    expect(ARCHIVE_DUE_SQL).toContain("archive_state='pending'"); expect(ARCHIVE_DUE_SQL).toContain("10 minutes");
  });
});

describe("against the real checkers", () => {
  const python = [".venv/bin/python", "python3"].map((p) => (p.startsWith(".") ? join(ROOT, p) : p)).find((p) => p.includes("/") ? existsSync(p) : spawnSync("which", [p]).status === 0);

  function git(repo: string, ...args: string[]): string { return execFileSync("git", ["-C", repo, ...args], { encoding: "utf8" }); }

  it.skipIf(!python)("two submissions for one slug both pass check_archive_pr.py and lint_ledger.py", async () => {
    const app = testApp(db);
    const repo = mkdtempSync(join(process.env.TMPDIR ?? tmpdir(), "kogaion-repo-"));
    git(repo, "init", "-q", "-b", "main"); git(repo, "config", "user.email", "t@t"); git(repo, "config", "user.name", "t");
    writeFileSync(join(repo, "ledger.jsonl"), '{"slug": "old", "status": "OPEN", "N": 3, "T": 0.5, "target": "prove it", "lit_verdict": "open", "next_step": "solve"}\n');
    mkdirSync(join(repo, "problems/old"), { recursive: true }); writeFileSync(join(repo, "problems/old/statement.md"), "# old\n");
    git(repo, "add", "-A"); git(repo, "commit", "-qm", "base");
    const [pid, sid1] = await acceptedSubmission(app, lab);
    await review(app, sid1, { gate: "novelty", verdict: "new", report: "r" });
    const [, sid2] = await acceptedSubmission(app, lab2, "lean", PAYLOAD, pid);
    await review(app, sid2, { gate: "novelty", verdict: "new", report: "r" });
    for (const [n, sid] of [sid1, sid2].entries()) {
      // a fake GitHub whose "main" is the real repo's main
      const names = git(repo, "ls-tree", "-r", "--name-only", "main").split("\n").filter(Boolean);
      const gh = new FakeGitHub(Object.fromEntries(names.map((p) => [p, execFileSync("git", ["-C", repo, "show", `main:${p}`])])));
      expect((await runPending(db, gh.client(), 1))[0][0]).toBe(sid);
      const id6 = sid.replace(/-/g, "").slice(0, 6);
      const branch = `bot/p1-${id6}`;
      // lay the bot's tree (base = main) onto a branch of the real repo, as GitHub would
      git(repo, "checkout", "-q", "-B", branch, "main");
      for (const e of gh.trees.tree1.tree) {
        mkdirSync(dirname(join(repo, e.path)), { recursive: true });
        writeFileSync(join(repo, e.path), gh.blobs[e.sha]);
      }
      git(repo, "add", "-A"); git(repo, "commit", "-qm", branch);
      const added = git(repo, "diff", "--name-status", "main...HEAD").split("\n").filter(Boolean).map((l) => l.split("\t"));
      const check = spawnSync(python!, [join(ROOT, "scripts/check_archive_pr.py"), "--base", "main", "--head", "HEAD", "--repo", repo], { encoding: "utf8" });
      expect(check.status, check.stdout + check.stderr).toBe(0);
      const outside = new Set(added.filter(([, p]) => p !== "ledger.jsonl" && !p.startsWith(`problems/p1/submissions/${id6}/`)).map(([, p]) => p));
      expect(outside).toEqual(n ? new Set() : new Set(["problems/p1/statement.md", "problems/p1/writeup.tex", "problems/p1/verification-shared.md"]));
      expect(added.filter(([, p]) => p !== "ledger.jsonl").every(([s]) => s === "A")).toBe(true);
      const lint = spawnSync(python!, [join(ROOT, "scripts/lint_ledger.py"), repo], { encoding: "utf8", cwd: ROOT });
      expect(lint.status, lint.stdout + lint.stderr).toBe(0);
      git(repo, "checkout", "-q", "main"); git(repo, "merge", "-q", "--ff-only", branch);
    }
  });
});
