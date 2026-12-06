// Build-time rendering of the TeX that problem statements and result summaries carry (they are quoted verbatim from
// the sources, so `$...$`, `$$...$$`, `\[...\]`, `\(...\)`, an occasional `<math>` block and a few text-mode macros
// such as `\textbf{}` and `{\bf }` all occur). Math goes through KaTeX; text is HTML-escaped and gets the handful of
// macros below. Nothing here runs in the browser: the pages are static, so crawlers see the rendered formula too.
import katex from "katex";

export type Segment = { kind: "text" | "inline" | "display"; src: string };

/** Split a string into text and math segments. An unmatched delimiter (a lone `$100`) stays literal text. */
export function splitTex(s: string): Segment[] {
  const out: Segment[] = [];
  let text = "";
  let i = 0;
  const flush = () => { if (text) { out.push({ kind: "text", src: text }); text = ""; } };
  const take = (open: string, close: string, kind: "inline" | "display"): boolean => {
    const j = s.indexOf(close, i + open.length);
    if (j < 0) return false;
    flush();
    out.push({ kind, src: s.slice(i + open.length, j) });
    i = j + close.length;
    return true;
  };
  while (i < s.length) {
    if (s.startsWith("\\$", i)) { text += "$"; i += 2; continue; }
    if (s.startsWith("$$", i) && take("$$", "$$", "display")) continue;
    if (s.startsWith("\\[", i) && take("\\[", "\\]", "display")) continue;
    if (s.startsWith("\\(", i) && take("\\(", "\\)", "inline")) continue;
    if (s[i] === "<") {
      const m = /^<math\b[^>]*>/.exec(s.slice(i));
      if (m && take(m[0], "</math>", /display\s*=\s*"block"/.test(m[0]) ? "display" : "inline")) continue;
    }
    if (s[i] === "$" && take("$", "$", "inline")) continue;
    text += s[i++];
  }
  flush();
  return out;
}

export function escapeHtml(s: string): string {
  return s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
}

// Text-mode macros seen in the ledger. Applied after escaping, so the replacement tags are the only HTML in the text.
const TEXT_MACROS: [RegExp, string][] = [
  [/\\textbf\{([^{}]*)\}/g, "<b>$1</b>"],
  [/\\(?:textit|emph)\{([^{}]*)\}/g, "<i>$1</i>"],
  [/\\texttt\{([^{}]*)\}/g, "<code>$1</code>"],
  [/\{\\bf\s+([^{}]*)\}/g, "<b>$1</b>"],
  [/\{\\(?:it|em)\s+([^{}]*)\}/g, "<i>$1</i>"],
  [/''([^']+)''/g, "<i>$1</i>"],          // wiki italics, which come with the <math> blocks
];

export function renderText(s: string): string {
  let h = escapeHtml(s);
  for (const [re, rep] of TEXT_MACROS) h = h.replace(re, rep);
  return h;
}

export function renderMath(src: string, display: boolean): string {
  try {
    return katex.renderToString(src, { displayMode: display, throwOnError: false, strict: "ignore" });
  } catch {
    return `<code>${escapeHtml(display ? `$$${src}$$` : `$${src}$`)}</code>`;   // KaTeX gave up: show the source, never nothing
  }
}

/** HTML for a ledger text field. The result is only ever placed with dangerouslySetInnerHTML by components/Tex. */
export function renderTex(s: string): string {
  return splitTex(s).map((seg) => (seg.kind === "text" ? renderText(seg.src) : renderMath(seg.src, seg.kind === "display"))).join("");
}
