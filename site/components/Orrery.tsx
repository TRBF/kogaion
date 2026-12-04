"use client";
import { useEffect, useRef, useState, type KeyboardEvent as RKeyboardEvent, type MouseEvent as RMouseEvent, type PointerEvent as RPointerEvent } from "react";
import ShapeEl from "@/components/ShapeEl";
import { STATUS_LABEL, fmtDate, type HistoryEntry } from "@/lib/labels";
import { beadPoint3, beadShapes, coreShapes, depthOpacity, project, r2, ring3, ringFrame, ringRadius, strokeFor, type Journey, type Ring, type Vec3 } from "@/lib/sigil";

const TILT = 0.25;
const STEPS = 72;
const IDLE_SPIN = 0.35;      // rad/s, unlocked rings and idle yaw
const DRAG_THRESHOLD = 4;    // px before a pointerdown counts as a drag, not a click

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

/** Mounted only when `journey` is present, so no hook or rAF loop ever runs for a problem that lacks one. */
function OrreryFigure({ journey, status, history, size }: { journey: Journey; status: string; history: HistoryEntry[]; size: number }) {
  const [yaw, setYaw] = useState(0);
  const [t, setT] = useState(0);
  const [hover, setHover] = useState<number | null>(null);
  const hoverRef = useRef<number | null>(null);  // mirrors `hover` for the rAF tick (no stale closure)
  useEffect(() => { hoverRef.current = hover; }, [hover]);
  const [picked, setPicked] = useState<number | null>(null);
  const host = useRef<HTMLDivElement>(null);
  const drag = useRef<{ x: number; y: number; yaw: number; dragging: boolean } | null>(null);
  const dragged = useRef(false);   // set once a gesture crosses the drag threshold; click handlers consume+reset it
  const onScreen = useRef(false);  // IntersectionObserver state
  const visible = useRef(true);    // !document.hidden
  const live = useRef(false);      // onScreen && visible
  const raf = useRef(0);

  // Animation loop: idle yaw and spinning unlocked rings. Starts/stops as `live` flips, instead of
  // ticking every frame with a gated body, so no frames run while off screen or the tab is hidden.
  useEffect(() => {
    if (typeof window === "undefined") return;
    if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return; // static frame; drag still works

    let last = performance.now();
    const tick = (now: number) => {
      const dt = Math.min(0.1, (now - last) / 1000); last = now;
      // Idle motion pauses while dragging and while a bead is hovered or focused, so its tooltip stays put.
      if (!drag.current && hoverRef.current == null) { setYaw((y) => y + dt * IDLE_SPIN); setT((v) => v + dt); }
      raf.current = requestAnimationFrame(tick);
    };
    const start = () => { last = performance.now(); raf.current = requestAnimationFrame(tick); };
    const stop = () => { cancelAnimationFrame(raf.current); raf.current = 0; };
    const sync = () => {
      const next = onScreen.current && visible.current;
      if (next === live.current) return;
      live.current = next;
      if (next) start(); else stop();
    };

    const io = host.current
      ? new IntersectionObserver((es) => { onScreen.current = es.some((e) => e.isIntersecting); sync(); })
      : null;
    if (host.current && io) io.observe(host.current);

    visible.current = !document.hidden;
    const vis = () => { visible.current = !document.hidden; sync(); };
    document.addEventListener("visibilitychange", vis);

    return () => {
      stop();
      io?.disconnect();
      document.removeEventListener("visibilitychange", vis);
      live.current = false;
      onScreen.current = false; // so a remount's sync() sees a fresh "off" state and can start the loop again
    };
  }, []);

  useEffect(() => {
    const esc = (e: KeyboardEvent) => { if (e.key === "Escape") setPicked(null); };
    document.addEventListener("keydown", esc);
    return () => document.removeEventListener("keydown", esc);
  }, []);

  const d = frame(journey, yaw, t);
  const beadScale = (ring: number) => (journey.rings[ring].to - journey.rings[ring].from > 12 ? 0.7 : 1);
  const dim = (ring: number) => (picked == null || picked === ring ? 1 : 0.15);
  const hovered = hover == null ? null : journey.events[hover];
  const hoverBead = hover == null ? null : d.beads.find((b) => b.event === hover) ?? null;

  const pickRing = (ring: number) => {
    setPicked((p) => (p === ring ? null : ring));
  };
  const onBeadKeyDown = (e: RKeyboardEvent<SVGGElement>, ring: number) => {
    if (e.key === "Enter" || e.key === " " || e.key === "Spacebar") { e.preventDefault(); pickRing(ring); }
  };

  const onDown = (e: RPointerEvent<SVGSVGElement>) => {
    dragged.current = false; // every new gesture starts clean, even one that follows a swallowed post-drag click
    if (e.button !== 0) return; // left button only; right/middle never start a drag
    drag.current = { x: e.clientX, y: e.clientY, yaw, dragging: false };
  };
  const onMove = (e: RPointerEvent<SVGSVGElement>) => {
    const g = drag.current;
    if (!g) return;
    if (e.buttons === 0) { onUp(); return; } // button released outside the svg; onUp/onPointerUp never fired there
    const dx = e.clientX - g.x;
    const dy = e.clientY - g.y;
    if (!g.dragging) {
      if (Math.hypot(dx, dy) <= DRAG_THRESHOLD) return;
      g.dragging = true;
      dragged.current = true;
      e.currentTarget.setPointerCapture(e.pointerId); // capture only now, so an un-dragged click still reaches the path/bead
    }
    setYaw(g.yaw + dx * 0.01);
  };
  const onUp = () => { drag.current = null; };
  const onLeave = () => { if (drag.current && !drag.current.dragging) drag.current = null; }; // released off-svg before crossing the threshold
  const onClickCapture = (e: RMouseEvent<SVGSVGElement>) => {
    if (dragged.current) { e.stopPropagation(); dragged.current = false; } // swallow the click that immediately follows a drag
  };

  return (
    <div className="orrery" style={{ width: size }} ref={host}>
      <div className="orrery__stage">
        <svg width={size} height={size} viewBox="-120 -120 240 240" role="group" aria-label={`research history as an orrery, ${STATUS_LABEL[status] ?? status}`}
          onPointerDown={onDown} onPointerMove={onMove} onPointerUp={onUp} onPointerCancel={onUp} onPointerLeave={onLeave} onClickCapture={onClickCapture}>
          {d.rings.map((r) => {
            const st = strokeFor(r.status);
            const depth = r.pts.reduce((a, p) => a + p[2], 0) / r.pts.length;
            const path = polyline(r.pts);
            return (
              <g key={`r${r.ring}`}>
                <path d={path} fill="none" stroke="currentColor" className="orrery__ring"
                  strokeWidth={r.locked ? r2(st.width * 0.6 + 0.6) : 1} strokeDasharray={r.locked ? (st.dash === "none" ? undefined : st.dash) : "3 3"}
                  opacity={r2(depthOpacity(depth) * dim(r.ring))} onClick={() => pickRing(r.ring)} />
                <path d={path} fill="none" stroke="transparent" strokeWidth={8} className="orrery__ring" style={{ pointerEvents: "stroke" }} onClick={() => pickRing(r.ring)} />
              </g>
            );
          })}
          {d.beads.filter((b) => b.kind === "verify").map((b) => <line key={`s${b.event}`} x1={r2(b.p[0])} y1={r2(b.p[1])} x2={r2(d.core[0])} y2={r2(d.core[1])} stroke="currentColor" strokeWidth={0.8} opacity={r2(depthOpacity(b.p[2]) * dim(b.ring))} />)}
          {d.beads.map((b) => {
            const e = journey.events[b.event];
            const noteOrKind = noteFor(history, e.h) || e.kind;
            const label = `${fmtDate(e.t)} ${noteOrKind.split(/(?<=\.)\s/)[0]}`.trim();
            return (
              <g key={`b${b.event}`} className="orrery__bead" tabIndex={0} role="img" aria-label={label}
                onMouseEnter={() => setHover(b.event)} onMouseLeave={() => setHover(null)} onFocus={() => setHover(b.event)} onBlur={() => setHover(null)}
                onClick={() => pickRing(b.ring)} onKeyDown={(e) => onBeadKeyDown(e, b.ring)}>
                {beadShapes(b.kind, b.p[0], b.p[1], (1 - b.p[2] / 700) * beadScale(b.ring)).map((s, j) =>
                  <ShapeEl key={j} s={s} opacity={depthOpacity(b.p[2]) * dim(b.ring)} />)}
                <circle cx={r2(b.p[0])} cy={r2(b.p[1])} r={9} fill="transparent" />
              </g>
            );
          })}
          {coreShapes(status, 9).map((s, i) => <ShapeEl key={`c${i}`} s={s} />)}
        </svg>
        {hovered && hoverBead && (
          <div className="orrery__tip" style={{ left: `${r2(((hoverBead.p[0] + 120) / 240) * 100)}%`, top: `${r2(((hoverBead.p[1] + 120) / 240) * 100)}%` }}>
            <time>{fmtDate(hovered.t)}</time>{noteFor(history, hovered.h) || hovered.kind}
          </div>
        )}
      </div>
      {picked != null && (
        <ol className="hist orrery__list">
          {journey.events.slice(journey.rings[picked].from, journey.rings[picked].to).map((e, i) => (
            <li key={i}><time>{fmtDate(e.t)}</time>{noteFor(history, e.h) || e.kind}</li>
          ))}
          {journey.rings[picked].to === journey.rings[picked].from && <li><time>{STATUS_LABEL[journey.rings[picked].status ?? ""] ?? journey.rings[picked].status}</time>status set without a note</li>}
        </ol>
      )}
      <p className="orrery__hint mono muted">{journey.events.length} {journey.events.length === 1 ? "event" : "events"} · drag to turn · click a ring</p>
    </div>
  );
}

export default function Orrery({ journey, status, history, size = 280 }: { journey?: Journey; status: string; history: HistoryEntry[]; size?: number }) {
  if (!journey) return null;
  return <OrreryFigure journey={journey} status={status} history={history} size={size} />;
}
