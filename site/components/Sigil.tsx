import ShapeEl from "@/components/ShapeEl";
import { STATUS_LABEL } from "@/lib/data";
import { arcPath, beadShapes, clockLayout, coreShapes, ladderNotches, statusArcs, strokeFor, type Journey } from "@/lib/sigil";

const R = 100;

/** The flat research-history badge: events on a clock, verifier spokes, status ring, ladder notches, status core. */
export default function Sigil({ journey, status, size = 28 }: { journey?: Journey; status: string; size?: number }) {
  if (!journey) return null;
  const pts = clockLayout(journey.events, R);
  const line = pts.map((p, i) => `${i ? "L" : "M"}${p.x.toFixed(1)},${p.y.toFixed(1)}`).join(" ");
  return (
    <svg className="sigil" width={size} height={size} viewBox="-112 -112 224 224" role="img" aria-label={`research history, ${STATUS_LABEL[status] ?? status}`}>
      {statusArcs(journey.events).map((a, i) => {
        const st = strokeFor(a.status);
        return <path key={`a${i}`} d={arcPath(a.a0, a.a1, 104)} fill="none" stroke="currentColor" strokeWidth={st.width} strokeDasharray={st.dash === "none" ? undefined : st.dash} />;
      })}
      {journey.events.length === 0 && <circle r={104} fill="none" stroke="currentColor" strokeWidth={1} />}
      {ladderNotches(journey.ladder, 104).map((s, i) => <ShapeEl key={`l${i}`} s={s} />)}
      {pts.length > 1 && <path d={line} fill="none" stroke="currentColor" strokeWidth={1.2} strokeLinejoin="round" />}
      {pts.filter((p) => p.kind === "verify").map((p) => <line key={`s${p.i}`} x1={p.x} y1={p.y} x2={0} y2={0} stroke="currentColor" strokeWidth={0.8} />)}
      {pts.flatMap((p) => beadShapes(p.kind, p.x, p.y, 1.3).map((s, j) => <ShapeEl key={`b${p.i}-${j}`} s={s} />))}
      {coreShapes(status, 11).map((s, i) => <ShapeEl key={`c${i}`} s={s} />)}
    </svg>
  );
}
