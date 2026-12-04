"use client";
import ShapeEl from "@/components/ShapeEl";
import { STATUS_LABEL, fmtDate, type HistoryEntry } from "@/lib/data";
import { beadPoint3, beadShapes, coreShapes, depthOpacity, project, ring3, ringFrame, ringRadius, strokeFor, type Journey, type Ring, type Vec3 } from "@/lib/sigil";

const TILT = 0.25;
const STEPS = 72;
const IDLE_SPIN = 0.35;      // rad/s, unlocked rings and idle yaw

type Bead = { ring: number; event: number; p: Vec3; kind: string };
type Drawn = { rings: { ring: number; pts: Vec3[]; status: string | null; locked: boolean }[]; beads: Bead[]; core: Vec3 };

/** Everything to draw for one frame. Pure. `t` is seconds; unlocked rings spin with it. */
export function frame(journey: Journey, yaw: number, t: number): Drawn {
  const n = journey.rings.length;
  const rings = journey.rings.map((r: Ring, i: number) => {
    const spin = r.locked ? i : i + t * IDLE_SPIN * 2;
    return { ring: i, status: r.status, locked: r.locked, pts: ring3(ringRadius(i, n), ringFrame(i), spin, STEPS).map((p) => project(p, yaw, TILT)) };
  });
  const beads: Bead[] = [];
  journey.rings.forEach((r, i) => {
    const count = r.to - r.from, spin = r.locked ? i : i + t * IDLE_SPIN * 2;
    for (let j = 0; j < count; j++) {
      const e = journey.events[r.from + j];
      if (!e) continue;
      beads.push({ ring: i, event: r.from + j, kind: e.kind, p: project(beadPoint3(ringRadius(i, n), ringFrame(i), spin, j, count), yaw, TILT) });
    }
  });
  return { rings, beads, core: project([0, 0, 0], yaw, TILT) };
}

function polyline(pts: Vec3[]): string { return pts.map((p, i) => `${i ? "L" : "M"}${p[0].toFixed(1)},${p[1].toFixed(1)}`).join(" "); }

export function noteFor(history: HistoryEntry[], h: number | null): string { return h == null ? "" : history[h]?.note ?? ""; }

export default function Orrery({ journey, status, history, size = 280 }: { journey?: Journey; status: string; history: HistoryEntry[]; size?: number }) {
  if (!journey) return null;
  const d = frame(journey, 0, 0);
  const beadScale = (ring: number) => (journey.rings[ring].to - journey.rings[ring].from > 12 ? 0.7 : 1);
  return (
    <div className="orrery" style={{ width: size }}>
      <svg width={size} height={size} viewBox="-120 -120 240 240" role="img" aria-label={`research history as an orrery, ${STATUS_LABEL[status] ?? status}`}>
        {d.rings.map((r) => {
          const st = strokeFor(r.status);
          const depth = r.pts.reduce((a, p) => a + p[2], 0) / r.pts.length;
          return <path key={`r${r.ring}`} d={polyline(r.pts)} fill="none" stroke="currentColor"
            strokeWidth={r.locked ? st.width * 0.6 + 0.6 : 1} strokeDasharray={r.locked ? (st.dash === "none" ? undefined : st.dash) : "3 3"} opacity={depthOpacity(depth)} />;
        })}
        {d.beads.filter((b) => b.kind === "verify").map((b) => <line key={`s${b.event}`} x1={b.p[0]} y1={b.p[1]} x2={d.core[0]} y2={d.core[1]} stroke="currentColor" strokeWidth={0.8} opacity={depthOpacity(b.p[2])} />)}
        {d.beads.flatMap((b) => beadShapes(b.kind, b.p[0], b.p[1], (1 - b.p[2] / 700) * beadScale(b.ring)).map((s, j) =>
          <ShapeEl key={`b${b.event}-${j}`} s={s} opacity={depthOpacity(b.p[2])} />))}
        {coreShapes(status, 9).map((s, i) => <ShapeEl key={`c${i}`} s={s} />)}
      </svg>
      <p className="orrery__hint mono muted">{journey.events.length} events · {fmtDate(journey.events[0]?.t)}{journey.events.length > 1 ? ` → ${fmtDate(journey.events[journey.events.length - 1].t)}` : ""}</p>
    </div>
  );
}
