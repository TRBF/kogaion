"use client";
import { useEffect, useRef } from "react";
import { GRID_12x36, ROWS, COLS } from "@/lib/certificate";

// Five colours, five monochrome textures on a 4x4 sub-pixel grid (1 = ink).
const TEXTURES: number[][] = [
  [1,1,1,1, 1,1,1,1, 1,1,1,1, 1,1,1,1],           // 0: solid
  [1,1,1,1, 1,0,1,1, 1,1,1,1, 1,1,0,1],           // 1: 87%
  [1,0,1,0, 0,1,0,1, 1,0,1,0, 0,1,0,1],           // 2: checker
  [1,0,0,0, 0,0,1,0, 0,0,0,0, 0,1,0,0],           // 3: sparse
  [0,0,0,0, 0,0,0,0, 0,0,0,0, 0,0,0,0],           // 4: empty
];

function seededOrder(n: number, seed = 12 * 36) {
  const a = Array.from({ length: n }, (_, i) => i);
  let s = seed;
  for (let i = n - 1; i > 0; i--) {
    s = (s * 1103515245 + 12345) & 0x7fffffff;
    const j = s % (i + 1);
    [a[i], a[j]] = [a[j], a[i]];
  }
  return a;
}

export default function Certificate() {
  const ref = useRef<HTMLCanvasElement>(null);

  useEffect(() => {
    const canvas = ref.current;
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;
    const reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    const scheme = window.matchMedia("(prefers-color-scheme: dark)");
    const css = () => {
      const st = getComputedStyle(document.documentElement);
      return { paper: st.getPropertyValue("--paper").trim() || "#fff", ink: st.getPropertyValue("--ink").trim() || "#000", rule: st.getPropertyValue("--rule").trim() || "#e5e5e5" };
    };
    let col = css();
    const order = seededOrder(ROWS * COLS);
    let raf = 0;
    let start = 0;
    const DURATION = 2800;

    function layout() {
      const w = canvas!.clientWidth;
      const cell = Math.floor(w / COLS);
      const W = cell * COLS, H = cell * ROWS;
      const dpr = window.devicePixelRatio || 1;
      canvas!.width = W * dpr; canvas!.height = H * dpr;
      canvas!.style.height = H + "px";
      ctx!.setTransform(dpr, 0, 0, dpr, 0, 0);
      return cell;
    }

    function drawCell(cell: number, r: number, c: number) {
      const colour = Number(GRID_12x36[r][c]);
      const tex = TEXTURES[colour];
      const x0 = c * cell, y0 = r * cell;
      ctx!.fillStyle = col.paper;
      ctx!.fillRect(x0, y0, cell, cell);
      const sub = cell / 4;
      ctx!.fillStyle = col.ink;
      for (let i = 0; i < 16; i++) {
        if (tex[i]) ctx!.fillRect(x0 + (i % 4) * sub, y0 + Math.floor(i / 4) * sub, Math.ceil(sub), Math.ceil(sub));
      }
      // hairline so empty cells still read as cells
      ctx!.strokeStyle = col.rule; ctx!.lineWidth = 1;
      ctx!.strokeRect(x0 + 0.5, y0 + 0.5, cell - 1, cell - 1);
    }

    function frame(now: number) {
      if (!start) start = now;
      const cell = layout();
      const t = reduce ? 1 : Math.min(1, (now - start) / DURATION);
      const eased = 1 - Math.pow(1 - t, 3);
      const shown = Math.floor(eased * order.length);
      ctx!.fillStyle = col.paper;
      ctx!.fillRect(0, 0, canvas!.width, canvas!.height);
      for (let k = 0; k < shown; k++) {
        const idx = order[k];
        drawCell(cell, Math.floor(idx / COLS), idx % COLS);
      }
      if (shown < order.length) {
        // the "cursor": the cell being assigned right now
        const idx = order[shown];
        const r = Math.floor(idx / COLS), c = idx % COLS;
        ctx!.fillStyle = col.ink;
        ctx!.fillRect(c * cell, r * cell, cell, cell);
        raf = requestAnimationFrame(frame);
      }
    }

    raf = requestAnimationFrame(frame);
    const ro = new ResizeObserver(() => { start = 0; cancelAnimationFrame(raf); raf = requestAnimationFrame(frame); });
    ro.observe(canvas);
    const onScheme = () => { col = css(); start = 0; cancelAnimationFrame(raf); raf = requestAnimationFrame(frame); };
    scheme.addEventListener("change", onScheme);
    return () => { cancelAnimationFrame(raf); ro.disconnect(); scheme.removeEventListener("change", onScheme); };
  }, []);

  return (
    <canvas
      ref={ref}
      className="cert"
      role="img"
      aria-label="A 12 by 36 grid coloured with five monochrome textures so that no axis-parallel rectangle has four corners of the same colour."
    />
  );
}
