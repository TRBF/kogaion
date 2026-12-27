import { describe, expect, it } from "vitest";
import { countByStatus, displayTitle, own, statusLabel, statusMeaning, verdictText } from "./board";
import type { SharedProblem } from "./shared";

const prob = (over: Partial<SharedProblem>): SharedProblem => ({
  id: "b6cd5e2d-7577-4384-86f5-bfcb4679fc63", slug: null, title: null, source_key: null, source_url: null,
  status: "OPEN", live_claims: 0, claims: [], assessment: null, accepted: null, ...over,
});

describe("own", () => {
  it("reads only own properties: keys come from other labs' slugs and statuses", () => {
    const rec: Record<string, string> = { "a-b": "A" };
    expect(own(rec, "a-b")).toBe("A");
    expect(own(rec, "missing")).toBeUndefined();
    expect(own(rec, null)).toBeUndefined();
    expect(own(rec, "__proto__")).toBeUndefined();
    expect(own(rec, "constructor")).toBeUndefined();
    expect(own(rec, "toString")).toBeUndefined();
  });
});

describe("displayTitle", () => {
  const titles = { "ctln-proper-sources-die": "Every proper source of a CTLN dies" };
  it("prefers the local title, then the board title, slug, id prefix", () => {
    expect(displayTitle(prob({ slug: "ctln-proper-sources-die", title: "x" }), titles)).toBe("Every proper source of a CTLN dies");
    expect(displayTitle(prob({ slug: "other", title: "Board title" }), titles)).toBe("Board title");
    expect(displayTitle(prob({ slug: "other" }), titles)).toBe("other");
    expect(displayTitle(prob({}), titles)).toBe("b6cd5e2d");
  });
  it("is a string even for a hostile slug (the 2026-12-06 __proto__ row crashed the ledger page)", () => {
    for (const slug of ["__proto__", "constructor", "prototype", "hasOwnProperty"]) {
      const t = displayTitle(prob({ slug, title: "whatever" }), titles);
      expect(typeof t).toBe("string");
      expect(t).toBe("whatever");
    }
    expect(displayTitle(prob({ slug: "__proto__", title: null }), titles)).toBe("__proto__");
  });
});

describe("verdictText", () => {
  it("counts labs per negative verdict and ignores what it does not know", () => {
    expect(verdictText(prob({}))).toBe("");
    expect(verdictText(prob({ verdicts: { already_solved: 1 } }))).toBe("1 lab says already solved");
    expect(verdictText(prob({ verdicts: { parked: 1, already_solved: 2, hacked: 9 } }))).toBe("2 labs say already solved, 1 parked");
  });
});

describe("status helpers", () => {
  it("label and meaning fall back to the raw status and never to a prototype member", () => {
    expect(statusLabel("SOLVED_FORMAL")).toBe("solved, formal");
    expect(statusLabel("WEIRD")).toBe("weird");
    expect(statusLabel("constructor")).toBe("constructor");
    expect(statusMeaning("OPEN")).toMatch(/Registered/);
    expect(statusMeaning("__proto__")).toBe("");
  });
  it("counts statuses as own entries", () => {
    const c = countByStatus([prob({ status: "OPEN" }), prob({ status: "__proto__" }), prob({ status: "OPEN" })]);
    expect(c.get("OPEN")).toBe(2);
    expect(c.get("__proto__")).toBe(1);
    expect([...c.keys()].sort()).toEqual(["OPEN", "__proto__"]);
  });
});
