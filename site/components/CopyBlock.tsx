"use client";
import { useState } from "react";

export default function CopyBlock({ code, label }: { code: string; label: string }) {
  const [done, setDone] = useState(false);
  async function copy() {
    try { await navigator.clipboard.writeText(code); setDone(true); setTimeout(() => setDone(false), 1400); } catch {}
  }
  return (
    <div className="copy">
      <div className="copy__bar">
        <span className="mono muted">{label}</span>
        <button type="button" className="copy__btn mono" onClick={copy} aria-live="polite">{done ? "copied" : "copy"}</button>
      </div>
      <pre className="copy__pre"><code>{code}</code></pre>
    </div>
  );
}
