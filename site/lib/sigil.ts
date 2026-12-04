// Pure geometry for the sigil (flat badge) and the orrery (3D figure). No React, no DOM.
// Spec: docs/superpowers/specs/2026-12-04-orrery-visual-design.md. Hue never carries meaning here.

export type JourneyEvent = { t: string; kind: string; status: string | null; h: number | null };
export type Ring = { status: string | null; from: number; to: number; locked: boolean };
export type Ladder = Record<string, string>;
export type Journey = { events: JourneyEvent[]; rings: Ring[]; ladder: Ladder };
export type Vec3 = [number, number, number];
export type Shape =
  | { k: "circle"; cx: number; cy: number; r: number; fill: boolean; w?: number }
  | { k: "poly"; pts: [number, number][]; fill: boolean; w?: number }
  | { k: "line"; x1: number; y1: number; x2: number; y2: number; w: number; dash?: string }
  | { k: "path"; d: string; fill: boolean; w: number; dash?: string };
export type Stroke = { width: number; dash: string };

const STROKE: Record<string, Stroke> = {
  CANDIDATE: { width: 1, dash: "none" }, LITCHECK: { width: 1, dash: "none" },
  OPEN: { width: 2, dash: "4 2" }, IN_PROGRESS: { width: 2, dash: "4 2" },
  UNVERIFIED: { width: 2, dash: "1 3" },
  PARTIAL: { width: 5, dash: "none" }, SOLVED_INFORMAL: { width: 5, dash: "none" },
  SOLVED_FORMAL: { width: 8, dash: "none" },
  STALLED: { width: 1.5, dash: "6 6" }, SKIPPED: { width: 1, dash: "6 6" }, REJECTED: { width: 1, dash: "6 6" }, POLICY: { width: 1, dash: "6 6" },
  ALREADY_SOLVED: { width: 1, dash: "none" }, KNOWN_RESULT: { width: 1, dash: "none" },
  AMBIGUOUS: { width: 1, dash: "2 2" }, PARKED: { width: 1, dash: "2 6" },
};
export function strokeFor(status: string | null | undefined): Stroke {
  return (status && STROKE[status]) || { width: 1, dash: "none" };
}

export function coreShapes(status: string | null | undefined, r: number): Shape[] {
  const s = status ?? "";
  if (s === "SOLVED_FORMAL") return [{ k: "circle", cx: 0, cy: 0, r, fill: true }, { k: "circle", cx: 0, cy: 0, r: r * 1.6, fill: false, w: 1.2 }];
  if (s === "SOLVED_INFORMAL") return [{ k: "circle", cx: 0, cy: 0, r, fill: true }];
  const outline: Shape = { k: "circle", cx: 0, cy: 0, r: s === "CANDIDATE" || s === "LITCHECK" ? r * 0.55 : r, fill: false, w: 1.5 };
  const half = (sweep: 0 | 1): Shape => ({ k: "path", d: `M0,${-r} A${r},${r} 0 0,${sweep} 0,${r} Z`, fill: true, w: 0 });
  switch (s) {
    case "PARTIAL": return [outline, half(1)];
    case "OPEN": case "IN_PROGRESS": return [outline, { ...half(0) as Extract<Shape, { k: "path" }>, dash: "faint" }];  // faint left half (ShapeEl renders dash "faint" at 35% opacity)
    case "UNVERIFIED": case "AMBIGUOUS": return [outline, { k: "circle", cx: 0, cy: 0, r: r * 0.35, fill: true }];
    case "STALLED": case "SKIPPED": case "REJECTED": case "POLICY":
      return [outline, { k: "line", x1: -r * 0.8, y1: r * 0.8, x2: r * 0.8, y2: -r * 0.8, w: 1.5 }];
    case "ALREADY_SOLVED": case "KNOWN_RESULT": return [outline, { k: "circle", cx: 0, cy: 0, r: r * 0.5, fill: false, w: 1.2 }];
    default: return [outline];
  }
}

export function beadShapes(kind: string, x: number, y: number, s: number): Shape[] {
  switch (kind) {
    case "verify": return [{ k: "circle", cx: x, cy: y, r: 4.5 * s, fill: true }];
    case "lit": return [{ k: "circle", cx: x, cy: y, r: 3 * s, fill: false, w: 1.2 }];
    case "compute": return [{ k: "poly", pts: [[x - 4 * s, y - 4 * s], [x + 4 * s, y - 4 * s], [x + 4 * s, y + 4 * s], [x - 4 * s, y + 4 * s]], fill: false, w: 1.5 }];
    case "solve": return [{ k: "poly", pts: [[x, y - 6 * s], [x + 5.5 * s, y + 4 * s], [x - 5.5 * s, y + 4 * s]], fill: false, w: 1.5 }];
    case "writeup": return [{ k: "poly", pts: [[x, y - 5 * s], [x + 5 * s, y], [x, y + 5 * s], [x - 5 * s, y]], fill: true }];
    case "lean": return [{ k: "poly", pts: [[x, y - 7 * s], [x + 4 * s, y], [x, y + 7 * s], [x - 4 * s, y]], fill: true }];
    case "break": return [{ k: "line", x1: x - 4 * s, y1: y - 4 * s, x2: x + 4 * s, y2: y + 4 * s, w: 1.5 }];
    default: return [{ k: "circle", cx: x, cy: y, r: 1.5 * s, fill: true }];
  }
}

// Clock layout: angle = time (index), radius = kind (lit outermost, lean innermost). Fractions of R.
const CLOCK_RADIUS: Record<string, number> = { lit: 0.88, other: 0.8, compute: 0.7, break: 0.62, solve: 0.53, verify: 0.38, writeup: 0.25, lean: 0.17 };
function angleAt(i: number, n: number): number { return -Math.PI / 2 + (i / Math.max(n, 1)) * 2 * Math.PI; }

export function clockLayout(events: JourneyEvent[], R: number): { x: number; y: number; kind: string; i: number }[] {
  const n = events.length;
  return events.map((e, i) => {
    const a = angleAt(i, n), r = R * (CLOCK_RADIUS[e.kind] ?? CLOCK_RADIUS.other);
    return { x: r * Math.cos(a), y: r * Math.sin(a), kind: e.kind, i };
  });
}

export function statusArcs(events: JourneyEvent[]): { a0: number; a1: number; status: string | null }[] {
  const n = events.length, out: { a0: number; a1: number; status: string | null }[] = [];
  events.forEach((e, i) => {
    const last = out[out.length - 1];
    if (last && last.status === e.status) last.a1 = angleAt(i + 1, n);
    else out.push({ a0: angleAt(i, n), a1: angleAt(i + 1, n), status: e.status });
  });
  return out;
}

/** Round an emitted coordinate to 2 decimals, so server and client markup match byte for byte. */
export const r2 = (v: number): number => Math.round(v * 100) / 100;

export function arcPath(a0: number, a1: number, r: number): string {
  const f = (v: number) => Number(v.toFixed(3));
  const x0 = f(r * Math.cos(a0)), y0 = f(r * Math.sin(a0)), x1 = f(r * Math.cos(a1)), y1 = f(r * Math.sin(a1));
  if (a1 - a0 >= 2 * Math.PI - 1e-6) {
    // A single arc with coincident endpoints is dropped by SVG: draw the full circle as two half-arcs.
    const am = a0 + Math.PI, xm = f(r * Math.cos(am)), ym = f(r * Math.sin(am));
    return `M${x0},${y0} A${r},${r} 0 1,1 ${xm},${ym} A${r},${r} 0 1,1 ${x0},${y0}`;
  }
  const large = a1 - a0 > Math.PI ? 1 : 0;
  return `M${x0},${y0} A${r},${r} 0 ${large},1 ${x1},${y1}`;
}

const RUNGS = ["6.1", "6.2", "6.3", "6.4"];
export function ladderNotches(ladder: Ladder | undefined, R: number): Shape[] {
  if (!ladder) return [];
  const out: Shape[] = [];
  RUNGS.forEach((rung, i) => {
    const g = ladder[rung];
    if (g !== "done" && g !== "partial") return;
    const a = -Math.PI / 2 + (i * Math.PI) / 2, x = R * Math.cos(a), y = R * Math.sin(a);
    out.push({ k: "line", x1: x * 0.93, y1: y * 0.93, x2: x * 1.1, y2: y * 1.1, w: g === "done" ? 3 : 1.2 });
  });
  return out;
}

// --- 3D ----------------------------------------------------------------------------------------
// Right-handed, y down (SVG), camera looking along +z. yaw rotates about y, tilt about x, then weak perspective.
export function project(p: Vec3, yaw: number, tilt: number): Vec3 {
  const [x, y, z] = p;
  const c = Math.cos(yaw), s = Math.sin(yaw);
  const x1 = x * c + z * s, z1 = -x * s + z * c;
  const ct = Math.cos(tilt), st = Math.sin(tilt);
  const y2 = y * ct - z1 * st, z2 = y * st + z1 * ct;
  const f = 1 / (1 + z2 / 500);
  return [x1 * f, y2 * f, z2];
}

function orient(p: Vec3, axisTilt: number, spin: number): Vec3 {
  const y = p[1] * Math.cos(axisTilt) - p[2] * Math.sin(axisTilt), z = p[1] * Math.sin(axisTilt) + p[2] * Math.cos(axisTilt);
  const x2 = p[0] * Math.cos(spin) + z * Math.sin(spin), z2 = -p[0] * Math.sin(spin) + z * Math.cos(spin);
  return [x2, y, z2];
}

export function ring3(r: number, axisTilt: number, spin: number, steps: number): Vec3[] {
  const out: Vec3[] = [];
  for (let i = 0; i <= steps; i++) {
    const a = (i / steps) * 2 * Math.PI;
    out.push(orient([r * Math.cos(a), 0, r * Math.sin(a)], axisTilt, spin));
  }
  return out;
}

export function beadPoint3(r: number, axisTilt: number, spin: number, j: number, count: number): Vec3 {
  const a = ((j + 0.5) / Math.max(count, 1)) * 2 * Math.PI;
  return orient([r * Math.cos(a), 0, r * Math.sin(a)], axisTilt, spin);
}

const FRAMES = [0.3, 1.1, 0.6, 1.4, 0.9, 0.2, 1.25, 0.45];
export function ringFrame(i: number): number { return FRAMES[i % FRAMES.length]; }
export function ringRadius(i: number, count: number): number { return count <= 1 ? 70 : 30 + (70 * i) / (count - 1); }
export function depthOpacity(depth: number): number { return Math.max(0.25, Math.min(1, 0.65 - depth / 300)); }
