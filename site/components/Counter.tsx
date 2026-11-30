"use client";
import { useEffect, useRef, useState } from "react";

export default function Counter({ value }: { value: number }) {
  const [n, setN] = useState(value);
  const ref = useRef<HTMLSpanElement>(null);
  useEffect(() => {
    if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    const el = ref.current; if (!el) return;
    let raf = 0; const dur = 900 + Math.min(value, 50) * 10;
    const io = new IntersectionObserver(([e]) => {
      if (!e.isIntersecting) return;
      io.disconnect();
      const t0 = performance.now();
      const step = (now: number) => {
        const t = Math.min(1, (now - t0) / dur);
        setN(Math.round((1 - Math.pow(1 - t, 3)) * value));
        if (t < 1) raf = requestAnimationFrame(step);
      };
      setN(0); raf = requestAnimationFrame(step);
    }, { threshold: 0.4 });
    io.observe(el);
    return () => { io.disconnect(); cancelAnimationFrame(raf); };
  }, [value]);
  return <span ref={ref}>{n}</span>;
}
