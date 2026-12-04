import { describe, expect, it } from "vitest";
import { buildLeaderboard, classify } from "../../functions/api/routes/leaderboard.ts";
import type { SolveRow } from "../../functions/api/routes/leaderboard.ts";

const T = (d: number) => `2026-12-0${d}T10:00:00+00:00`;
function row(o: Partial<SolveRow> & { submission_id: string }): SolveRow {
  return { problem_id: "p-" + o.submission_id, accepted_at: T(1), fidelity_verdict: "pass", novelty_verdict: "new", archive_pr: null, lab_id: "lab-a",
    github_id: 1, github_login: "ada", github_avatar: "https://a/1", slug: "s-" + o.submission_id, title: "T " + o.submission_id, source_url: null, poster_github_id: null, ...o };
}

describe("classify", () => {
  it("follows the spec's outcome table and rejects everything else", () => {
    expect(classify("pass", "new")).toBe("formal");
    expect(classify("partial", "new")).toBe("partial");
    expect(classify("pass", "independent_reproof")).toBe("reproof");
    expect(classify("partial", "independent_reproof")).toBe("reproof");
    expect(classify("pass", "known")).toBe("known");
    expect(classify("partial", "known")).toBe("known");
    expect(classify("fail", "known")).toBeNull();
    expect(classify(null, "known")).toBeNull();
    expect(classify("fail", "new")).toBeNull();
    expect(classify("pass", null)).toBeNull();
    expect(classify(null, "new")).toBeNull();
  });
});

describe("buildLeaderboard", () => {
  it("aggregates several labs of one GitHub user and ranks lexicographically on the four counts", () => {
    const rows = [
      row({ submission_id: "a1", github_id: 1, github_login: "ada", lab_id: "lab-a", accepted_at: T(3) }),
      row({ submission_id: "a2", github_id: 1, github_login: "ada", lab_id: "lab-a2", accepted_at: T(1), fidelity_verdict: "partial" }),
      row({ submission_id: "b1", github_id: 2, github_login: "bob", lab_id: "lab-b", accepted_at: T(2), github_avatar: "https://a/2" }),
      row({ submission_id: "b2", github_id: 2, github_login: "bob", lab_id: "lab-b", accepted_at: T(4), novelty_verdict: "known" }),
      row({ submission_id: "b3", github_id: 2, github_login: "bob", lab_id: "lab-b", accepted_at: T(5), novelty_verdict: "independent_reproof" }),
    ];
    const lb = buildLeaderboard(rows, "F");
    expect(lb.fetched_at).toBe("F"); expect(lb.skipped).toBe(0);
    expect(lb.users.map((u) => [u.rank, u.login, u.formal, u.partial, u.reproof, u.known])).toEqual([[1, "ada", 1, 1, 0, 0], [2, "bob", 1, 0, 1, 1]]);
    const ada = lb.users[0];
    expect(ada).toMatchObject({ github_id: 1, avatar: "https://a/1", labs: 2, self_posted: 0, first_accepted_at: T(1), last_accepted_at: T(3) });
    expect(ada.solves.map((s) => [s.submission_id, s.outcome])).toEqual([["a1", "formal"], ["a2", "partial"]]);   // newest first
    expect(Object.keys(ada.solves[0]).sort()).toEqual(["accepted_at", "archive_pr", "outcome", "problem_id", "self_posted", "slug", "source_url", "submission_id", "title"]);
  });

  it("breaks ties on first acceptance then login, and never shares a rank", () => {
    const rows = [
      row({ submission_id: "z", github_id: 3, github_login: "zed", accepted_at: T(2) }),
      row({ submission_id: "y", github_id: 4, github_login: "yan", accepted_at: T(2) }),
      row({ submission_id: "x", github_id: 5, github_login: "xi", accepted_at: T(1) }),
    ];
    expect(buildLeaderboard(rows, "F").users.map((u) => [u.rank, u.login])).toEqual([[1, "xi"], [2, "yan"], [3, "zed"]]);
  });

  it("flags self-posted problems and counts them per user", () => {
    const rows = [row({ submission_id: "a", github_id: 1, poster_github_id: 1 }), row({ submission_id: "b", github_id: 1, poster_github_id: 2 })];
    const u = buildLeaderboard(rows, "F").users[0];
    expect(u.self_posted).toBe(1);
    expect(u.solves.map((s) => [s.submission_id, s.self_posted])).toEqual([["a", true], ["b", false]]);
  });

  it("skips rows outside the outcome table or without a timestamp, and drops unlinked labs", () => {
    const rows = [
      row({ submission_id: "ok" }),
      row({ submission_id: "nofid", fidelity_verdict: "fail" }),
      row({ submission_id: "notime", accepted_at: null }),
      row({ submission_id: "unlinked", github_id: null, github_login: null }),
    ];
    const lb = buildLeaderboard(rows, "F");
    expect(lb.skipped).toBe(2);
    expect(lb.users).toHaveLength(1); expect(lb.users[0].solves.map((s) => s.submission_id)).toEqual(["ok"]);
  });

  it("accepts a bigint github_id delivered as text and nulls missing slug and title", () => {
    const u = buildLeaderboard([row({ submission_id: "a", github_id: "123456789012", slug: null, title: null })], "F").users[0];
    expect(u.github_id).toBe(123456789012); expect(u.solves[0].slug).toBeNull(); expect(u.solves[0].title).toBeNull();
  });

  it("is empty with no rows", () => {
    expect(buildLeaderboard([], "F")).toEqual({ fetched_at: "F", skipped: 0, users: [] });
  });
});
