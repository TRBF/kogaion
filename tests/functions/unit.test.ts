// Unit tests of the API internals that the HTTP contract suite (tests/api, Python) cannot reach.
import { describe, expect, it } from "vitest";
import { charge } from "../../functions/api/auth.ts";
import { Db, databaseUrl, isoTimestamp } from "../../functions/api/db.ts";
import { ApiError } from "../../functions/api/errors.ts";
import { asciiJson, pyList, untrusted } from "../../functions/api/archive.ts";
import { GitHubError, GitHubUsers, StubGitHubUsers, githubUsersFromEnv } from "../../functions/api/github.ts";
import type { GitHubUserLookup, Transport } from "../../functions/api/github.ts";
import { lookupUser } from "../../functions/api/routes/labs.ts";
import { LOCAL_SLUG, SOURCE_KEY } from "../../functions/api/routes/problems.ts";

describe("db", () => {
  it("timestamps are serialized like Python's datetime.isoformat()", () => {
    expect(isoTimestamp("2026-12-01 20:52:07.123456+00")).toBe("2026-12-01T20:52:07.123456+00:00");
    expect(isoTimestamp("2026-12-01 20:52:07+00")).toBe("2026-12-01T20:52:07+00:00");
    expect(isoTimestamp("2026-12-01 20:52:07.5+00")).toBe("2026-12-01T20:52:07.500000+00:00");
    expect(isoTimestamp("2026-12-01 20:52:07.000000+00")).toBe("2026-12-01T20:52:07+00:00");
    expect(isoTimestamp("2026-12-01 22:52:07.25+02")).toBe("2026-12-01T20:52:07.250000+00:00"); // another session time zone normalises to UTC
    expect(isoTimestamp("2026-12-01 15:22:07+05:30")).toBe("2026-12-01T09:52:07+00:00");
    expect(() => isoTimestamp("garbage")).toThrow();
  });

  it("DATABASE_URL is the only connection string source and is named when missing", () => {
    expect(databaseUrl({ DATABASE_URL: "postgresql://u@db.example:5432/kogaion?sslmode=require" })).toBe("postgresql://u@db.example:5432/kogaion?sslmode=verify-full");
    expect(databaseUrl({ DATABASE_URL: "postgresql://u@h/d?sslmode=require&channel_binding=require" })).toBe("postgresql://u@h/d?sslmode=verify-full&channel_binding=require");
    expect(databaseUrl({ DATABASE_URL: "postgresql://u@h/d?sslmode=disable" })).toBe("postgresql://u@h/d?sslmode=disable");
    expect(() => databaseUrl({})).toThrow(/DATABASE_URL/);
    expect(() => databaseUrl({ NEON_DSN: "postgresql://old/kogaion" })).toThrow(/DATABASE_URL/); // the deprecated name is gone
  });

  it("charge refuses an unknown kind before touching SQL", async () => {
    const db = { one: async () => { throw new Error("must not be called"); } } as unknown as Db;
    await expect(charge(db, "00000000-0000-0000-0000-000000000000", "writes = 0, submissions" as any)).rejects.toThrow(/unknown kind/);
  });
});

describe("errors", () => {
  it("ApiError bodies carry error, detail, retry and extras", () => {
    expect(new ApiError(429, "budget_exceeded", "writes limit 200/day", true, { retry_after: 5 }).body()).toEqual({ error: "budget_exceeded", detail: "writes limit 200/day", retry: true, retry_after: 5 });
    expect(new ApiError(404, "not_found", "problem").body()).toEqual({ error: "not_found", detail: "problem", retry: false });
  });
});

describe("archive text helpers", () => {
  it("asciiJson matches json.dumps defaults", () => {
    expect(asciiJson({ slug: "a", t: "x\u0085y z", n: [1, "b"], q: null, b: true })).toBe('{"slug": "a", "t": "x\\u0085y\\u2028z", "n": [1, "b"], "q": null, "b": true}');
    expect(asciiJson("é")).toBe('"\\u00e9"');
    expect(asciiJson({ a: "tab\there" })).toBe('{"a": "tab\\there"}');
  });
  it("pyList matches Python's repr of a list of strings", () => {
    expect(pyList(["propext", "Classical.choice"])).toBe("['propext', 'Classical.choice']");
    expect(pyList([])).toBe("[]");
    expect(pyList(null)).toBe("None");
  });
  it("untrusted flattens Python-whitespace including NEL and strips backticks", () => {
    expect(untrusted("a\u0085b\n\nc `d`")).toBe("`a b c 'd'`");
    expect(untrusted("")).toBe("`(empty)`");
    expect(untrusted("x".repeat(3000), 10)).toBe("`xxxxxxxxxx [truncated]`");
  });
});

describe("github user lookup", () => {
  it("reads id, login and avatar from GET /user with the token as a bearer", async () => {
    const seen: { url: string; headers: Record<string, string> }[] = [];
    const t: Transport = async (_m, url, _b, headers) => { seen.push({ url, headers }); return [200, { id: 42, login: "octo", avatar_url: "https://a/42" }]; };
    const u = await new GitHubUsers(t).user("gho_x");
    expect(u).toEqual({ id: 42, login: "octo", avatar_url: "https://a/42" });
    expect(seen[0].url).toBe("https://api.github.com/user");
    expect(seen[0].headers.Authorization).toBe("Bearer gho_x");
  });

  it("maps a 401 and a malformed body to GitHubError", async () => {
    await expect(new GitHubUsers(async () => [401, { message: "Bad credentials" }]).user("x")).rejects.toMatchObject({ status: 401 });
    await expect(new GitHubUsers(async () => [200, { nope: true }]).user("x")).rejects.toBeInstanceOf(GitHubError);
    await expect(new GitHubUsers(async () => { throw new Error("socket"); }).user("x")).rejects.toMatchObject({ status: 502 });
  });

  it("the stub parses token:<id>:<login> and rejects anything else as 401", async () => {
    const s = new StubGitHubUsers();
    expect(await s.user("token:7:ada")).toEqual({ id: 7, login: "ada", avatar_url: "https://avatars.githubusercontent.com/u/7?v=4" });
    await expect(s.user("gho_real")).rejects.toMatchObject({ status: 401 });
    expect(githubUsersFromEnv({ KOGAION_GITHUB_USERS_STUB: "1" })).toBeInstanceOf(StubGitHubUsers);
    expect(githubUsersFromEnv({})).toBeInstanceOf(GitHubUsers);
  });
});

describe("lookupUser", () => {
  it("maps a GitHub transport failure to a retryable 502 github_unavailable", async () => {
    const orig = console.warn; console.warn = () => {};
    try {
      const users: GitHubUserLookup = { user: async () => { throw new GitHubError(500, "boom"); } };
      await expect(lookupUser(users, "x")).rejects.toMatchObject(
        { status: 502, code: "github_unavailable", retry: true });
    } finally { console.warn = orig; }
  });

  it("maps a 401 to a non-retryable 400 github_token_invalid", async () => {
    const orig = console.warn; console.warn = () => {};
    try {
      const users: GitHubUserLookup = { user: async () => { throw new GitHubError(401, "Bad credentials"); } };
      await expect(lookupUser(users, "x")).rejects.toMatchObject(
        { status: 400, code: "github_token_invalid" });
    } finally { console.warn = orig; }
  });

  it("maps a plain Error to a 502 as well", async () => {
    const orig = console.warn; console.warn = () => {};
    try {
      const users: GitHubUserLookup = { user: async () => { throw new Error("socket reset"); } };
      await expect(lookupUser(users, "x")).rejects.toMatchObject({ status: 502, code: "github_unavailable" });
    } finally { console.warn = orig; }
  });
});

describe("problem registration", () => {
  it("local_slug is a kebab-case identifier; prototype names and anything an object key could trip on are refused", () => {
    for (const ok of ["a", "gb2", "goldbach", "ctln-proper-sources-die", "erdos-1.2_x", "x".repeat(120)]) expect(LOCAL_SLUG.test(ok)).toBe(true);
    for (const bad of ["__proto__", "_x", "-x", ".x", "Goldbach", "a b", "a/b", "", "x".repeat(121), "slug\n"]) expect(LOCAL_SLUG.test(bad)).toBe(false);
  });
  it("source_key keeps its own alphabet", () => {
    expect(SOURCE_KEY.test("erdos:123")).toBe(true);
    expect(SOURCE_KEY.test("bogus:1")).toBe(false);
  });
});
