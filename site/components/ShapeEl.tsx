import type { Shape } from "@/lib/sigil";

/** One geometry primitive from lib/sigil as SVG, in currentColor. */
export default function ShapeEl({ s, opacity = 1 }: { s: Shape; opacity?: number }) {
  const faint = "dash" in s && s.dash === "faint";
  const o = faint ? opacity * 0.35 : opacity;
  switch (s.k) {
    case "circle":
      return s.fill
        ? <circle cx={s.cx} cy={s.cy} r={s.r} fill="currentColor" opacity={o} />
        : <circle cx={s.cx} cy={s.cy} r={s.r} fill="none" stroke="currentColor" strokeWidth={s.w ?? 1.2} opacity={o} />;
    case "poly":
      return <polygon points={s.pts.map((p) => `${p[0]},${p[1]}`).join(" ")} fill={s.fill ? "currentColor" : "var(--paper)"} stroke="currentColor" strokeWidth={s.fill ? 0 : (s.w ?? 1.5)} opacity={o} />;
    case "line":
      return <line x1={s.x1} y1={s.y1} x2={s.x2} y2={s.y2} stroke="currentColor" strokeWidth={s.w} strokeDasharray={s.dash && s.dash !== "faint" && s.dash !== "none" ? s.dash : undefined} opacity={o} />;
    case "path":
      return <path d={s.d} fill={s.fill ? "currentColor" : "none"} stroke={s.fill ? "none" : "currentColor"} strokeWidth={s.w} strokeDasharray={s.dash && s.dash !== "faint" && s.dash !== "none" ? s.dash : undefined} opacity={o} />;
  }
}
