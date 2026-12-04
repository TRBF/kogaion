"use client";
import { useEffect, useRef, useState, type PointerEvent as RPointerEvent } from "react";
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
  const spins = journey.rings.map((r: Ring, i: number) => (r.locked ? i : i + t * IDLE_SPIN * 2));
  const rings = journey.rings.map((r: Ring, i: number) => ({ ring: i, status: r.status, locked: r.locked, pts: ring3(ringRadius(i, n), ringFrame(i), spins[i], STEPS).map((p) => project(p, yaw, TILT)) }));
  const beads: Bead[] = [];
  journey.rings.forEach((r, i) => {
    const count = r.to - r.from, spin = spins[i];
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
  const [yaw, setYaw] = useState(0);
  const [t, setT] = useState(0);
  const [hover, setHover] = useState<number | null>(null);
  const [picked, setPicked] = useState<number | null>(null);
  const host = useRef<HTMLDivElement>(null);
  const drag = useRef<{ x: number; yaw: number } | null>(null);
  const live = useRef(true);        // on screen and tab visible
  const animate = useRef(true);     // false under prefers-reduced-motion

  // Animation loop: idle yaw and spinning unlocked rings, only while visible and not dragging.
  useEffect(() => {
    if (typeof window === "undefined") return;
    animate.current = !window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    if (!animate.current) return;
    let raf = 0, last = performance.now();
    const tick = (now: number) => {
      const dt = Math.min(0.1, (now - last) / 1000); last = now;
      if (live.current && !drag.current) { setYaw((y) => y + dt * IDLE_SPIN); setT((v) => v + dt); }
      raf = requestAnimationFrame(tick);
    };
    raf = requestAnimationFrame(tick);
    const io = host.current ? new IntersectionObserver((es) => { live.current = es.some((e) => e.isIntersecting) && !document.hidden; }) : null;
    if (host.current && io) io.observe(host.current);
    const vis = () => { live.current = !document.hidden; };
    document.addEventListener("visibilitychange", vis);
    return () => { cancelAnimationFrame(raf); io?.disconnect(); document.removeEventListener("visibilitychange", vis); };
  }, []);

  useEffect(() => {
    const esc = (e: KeyboardEvent) => { if (e.key === "Escape") setPicked(null); };
    document.addEventListener("keydown", esc);
    return () => document.removeEventListener("keydown", esc);
  }, []);

  if (!journey) return null;
  const d = frame(journey, yaw, t);
  const beadScale = (ring: number) => (journey.rings[ring].to - journey.rings[ring].from > 12 ? 0.7 : 1);
  const dim = (ring: number) => (picked == null || picked === ring ? 1 : 0.15);
  const hovered = hover == null ? null : journey.events[hover];
  const hoverBead = hover == null ? null : d.beads.find((b) => b.event === hover) ?? null;

  const onDown = (e: RPointerEvent<SVGSVGElement>) => { drag.current = { x: e.clientX, yaw }; e.currentTarget.setPointerCapture(e.pointerId); };
  const onMove = (e: RPointerEvent<SVGSVGElement>) => { if (drag.current) setYaw(drag.current.yaw + (e.clientX - drag.current.x) * 0.01); };
  const onUp = () => { drag.current = null; };

  return (
    <div className="orrery" style={{ width: size }} ref={host}>
      <svg width={size} height={size} viewBox="-120 -120 240 240" role="img" aria-label={`research history as an orrery, ${STATUS_LABEL[status] ?? status}`}
        onPointerDown={onDown} onPointerMove={onMove} onPointerUp={onUp} onPointerCancel={onUp}>
        {d.rings.map((r) => {
          const st = strokeFor(r.status);
          const depth = r.pts.reduce((a, p) => a + p[2], 0) / r.pts.length;
          return <path key={`r${r.ring}`} d={polyline(r.pts)} fill="none" stroke="currentColor" className="orrery__ring"
            strokeWidth={r.locked ? st.width * 0.6 + 0.6 : 1} strokeDasharray={r.locked ? (st.dash === "none" ? undefined : st.dash) : "3 3"}
            opacity={depthOpacity(depth) * dim(r.ring)} onClick={() => setPicked(picked === r.ring ? null : r.ring)} />;
        })}
        {d.beads.filter((b) => b.kind === "verify").map((b) => <line key={`s${b.event}`} x1={b.p[0]} y1={b.p[1]} x2={d.core[0]} y2={d.core[1]} stroke="currentColor" strokeWidth={0.8} opacity={depthOpacity(b.p[2]) * dim(b.ring)} />)}
        {d.beads.map((b) => {
          const e = journey.events[b.event];
          const label = `${fmtDate(e.t)} ${noteFor(history, e.h).split(/(?<=\.)\s/)[0]}`.trim();
          return (
            <g key={`b${b.event}`} className="orrery__bead" tabIndex={0} role="img" aria-label={label}
              onMouseEnter={() => setHover(b.event)} onMouseLeave={() => setHover(null)} onFocus={() => setHover(b.event)} onBlur={() => setHover(null)}
              onClick={() => setPicked(picked === b.ring ? null : b.ring)}>
              {beadShapes(b.kind, b.p[0], b.p[1], (1 - b.p[2] / 700) * beadScale(b.ring)).map((s, j) =>
                <ShapeEl key={j} s={s} opacity={depthOpacity(b.p[2]) * dim(b.ring)} />)}
              <circle cx={b.p[0]} cy={b.p[1]} r={9} fill="transparent" />
            </g>
          );
        })}
        {coreShapes(status, 9).map((s, i) => <ShapeEl key={`c${i}`} s={s} />)}
      </svg>
      {hovered && hoverBead && (
        <div className="orrery__tip" style={{ left: `${((hoverBead.p[0] + 120) / 240) * 100}%`, top: `${((hoverBead.p[1] + 120) / 240) * 100}%` }}>
          <time>{fmtDate(hovered.t)}</time>{noteFor(history, hovered.h) || hovered.kind}
        </div>
      )}
      {picked != null && (
        <ol className="hist orrery__list">
          {journey.events.slice(journey.rings[picked].from, journey.rings[picked].to).map((e, i) => (
            <li key={i}><time>{fmtDate(e.t)}</time>{noteFor(history, e.h) || e.kind}</li>
          ))}
          {journey.rings[picked].to === journey.rings[picked].from && <li><time>{STATUS_LABEL[journey.rings[picked].status ?? ""] ?? journey.rings[picked].status}</time>status set without a note</li>}
        </ol>
      )}
      <p className="orrery__hint mono muted">{journey.events.length} events · drag to turn · click a ring</p>
    </div>
  );
}
