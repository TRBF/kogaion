import { describe, expect, it } from "vitest";
import {
  arcPath, beadPoint3, beadShapes, clockLayout, coreShapes, depthOpacity, ladderNotches, project, ring3,
  ringFrame, ringRadius, statusArcs, strokeFor, type JourneyEvent,
} from "./sigil";

const ev = (kind: string, status: string): JourneyEvent => ({ t: "2026-11-27T00:00:00+00:00", kind, status, h: 0 });
const EVENTS = [ev("lit", "CANDIDATE"), ev("lit", "OPEN"), ev("compute", "OPEN"), ev("solve", "UNVERIFIED"),
  ev("verify", "UNVERIFIED"), ev("verify", "PARTIAL"), ev("writeup", "PARTIAL"), ev("mystery", "PARTIAL")];

describe("strokeFor", () => {
  it("styles known statuses and falls back to a hairline", () => {
    expect(strokeFor("PARTIAL")).toEqual({ width: 5, dash: "none" });
    expect(strokeFor("OPEN")).toEqual({ width: 2, dash: "4 2" });
    expect(strokeFor("UNVERIFIED")).toEqual({ width: 2, dash: "1 3" });
    expect(strokeFor("SOLVED_FORMAL").width).toBe(8);
    expect(strokeFor("WHATEVER")).toEqual({ width: 1, dash: "none" });
    expect(strokeFor(null)).toEqual({ width: 1, dash: "none" });
  });
});

describe("coreShapes", () => {
  it("always starts with the outline circle and never throws on unknown status", () => {
    for (const s of ["CANDIDATE", "OPEN", "UNVERIFIED", "PARTIAL", "SOLVED_INFORMAL", "SOLVED_FORMAL", "STALLED",
      "ALREADY_SOLVED", "AMBIGUOUS", "PARKED", "NOPE", null]) {
      const shapes = coreShapes(s, 10);
      expect(shapes.length).toBeGreaterThan(0);
      expect(shapes[0].k).toBe("circle");
    }
    expect(coreShapes("SOLVED_FORMAL", 10).filter((s) => s.k === "circle").length).toBe(2);
    expect(coreShapes("STALLED", 10).some((s) => s.k === "line")).toBe(true);
  });
});

describe("beadShapes", () => {
  it("maps each kind to a distinct shape and unknown kinds to a dot", () => {
    expect(beadShapes("verify", 0, 0, 1)[0]).toMatchObject({ k: "circle", fill: true });
    expect(beadShapes("lit", 0, 0, 1)[0]).toMatchObject({ k: "circle", fill: false });
    expect(beadShapes("solve", 0, 0, 1)[0].k).toBe("poly");
    expect(beadShapes("compute", 0, 0, 1)[0].k).toBe("poly");
    expect(beadShapes("break", 0, 0, 1)[0].k).toBe("line");
    expect(beadShapes("mystery", 5, 6, 1)[0]).toMatchObject({ k: "circle", cx: 5, cy: 6, fill: true });
  });
});

describe("clockLayout", () => {
  it("starts at the top, goes clockwise, and puts lit outside verify", () => {
    const pts = clockLayout(EVENTS, 100);
    expect(pts).toHaveLength(EVENTS.length);
    expect(pts[0].x).toBeCloseTo(0, 5);
    expect(pts[0].y).toBeLessThan(0);                       // first event straight up
    expect(pts[2].x).toBeGreaterThan(0);                    // a quarter lap later: to the right
    const r = (p: { x: number; y: number }) => Math.hypot(p.x, p.y);
    expect(r(pts[0])).toBeGreaterThan(r(pts[4]));           // lit outside verify
    expect(r(pts[4])).toBeGreaterThan(r(pts[6]));           // verify outside writeup
    expect(clockLayout([], 100)).toEqual([]);
  });
});

describe("statusArcs", () => {
  it("merges runs of equal status and spans the full circle", () => {
    const arcs = statusArcs(EVENTS);
    expect(arcs.map((a) => a.status)).toEqual(["CANDIDATE", "OPEN", "UNVERIFIED", "PARTIAL"]);
    expect(arcs[0].a0).toBeCloseTo(-Math.PI / 2);
    expect(arcs[arcs.length - 1].a1).toBeCloseTo(1.5 * Math.PI);
    expect(statusArcs([])).toEqual([]);
  });
  it("arcPath draws a large arc flag for spans over half a turn", () => {
    expect(arcPath(0, Math.PI / 2, 10)).toMatch(/A10,10 0 0,1/);
    expect(arcPath(0, 1.5 * Math.PI, 10)).toMatch(/A10,10 0 1,1/);
  });
  it("a one-event journey is a single full-circle run, drawn as two half-arcs", () => {
    const arcs = statusArcs([{ t: "2026-01-01", kind: "lit", status: "CANDIDATE", h: 0 }]);
    expect(arcs).toHaveLength(1);
    expect(arcs[0].a0).toBeCloseTo(-Math.PI / 2);
    expect(arcs[0].a1).toBeCloseTo(1.5 * Math.PI);
    const d = arcPath(arcs[0].a0, arcs[0].a1, 104);
    expect(d.match(/A/g)).toHaveLength(2);
    expect(d).toMatch(/^M0,-104 A104,104 0 1,1 0,104 A104,104 0 1,1 0,-104$/);
  });
});

describe("ladderNotches", () => {
  it("draws thick notches for done, thin for partial, none otherwise", () => {
    const n = ladderNotches({ "6.1": "done", "6.2": "partial", "6.3": "none", "6.4": "unknown" }, 100);
    expect(n).toHaveLength(2);
    expect(n[0]).toMatchObject({ k: "line", w: 3 });
    expect(n[1]).toMatchObject({ k: "line", w: 1.2 });
    expect(n[0].k === "line" && n[0].y1 < 0 && Math.abs(n[0].x1) < 1e-6).toBe(true);   // 6.1 at the top
    expect(ladderNotches(undefined, 100)).toEqual([]);
  });
});

describe("3d", () => {
  it("project leaves the origin alone and rotates a point on the x axis around y", () => {
    expect(project([0, 0, 0], 1.2, 0.3)).toEqual([0, 0, 0]);
    const [x, , depth] = project([10, 0, 0], Math.PI / 2, 0);
    expect(x).toBeCloseTo(0, 5);
    expect(Math.abs(depth)).toBeCloseTo(10, 5);
  });
  it("ring3 closes on itself and beadPoint3 lies on the ring", () => {
    const pts = ring3(50, 0.4, 0.7, 36);
    expect(pts).toHaveLength(37);
    expect(pts[0][0]).toBeCloseTo(pts[36][0], 6);
    expect(pts[0][2]).toBeCloseTo(pts[36][2], 6);
    const b = beadPoint3(50, 0.4, 0.7, 0, 4);
    expect(Math.hypot(b[0], b[1], b[2])).toBeCloseTo(50, 6);
  });
  it("ring frames and radii are deterministic and spread", () => {
    expect(ringFrame(2)).toBe(ringFrame(2));
    expect(ringFrame(0)).not.toBe(ringFrame(1));
    expect(ringRadius(0, 1)).toBe(70);
    expect(ringRadius(0, 3)).toBe(30);
    expect(ringRadius(2, 3)).toBe(100);
    expect(depthOpacity(-100)).toBeGreaterThan(depthOpacity(100));
    expect(depthOpacity(1e9)).toBeGreaterThanOrEqual(0.25);
  });
});
