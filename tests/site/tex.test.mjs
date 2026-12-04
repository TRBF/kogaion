// node --test tests/site/  (needs site/node_modules: run `npm ci` in site/ first)
import { test } from "node:test";
import assert from "node:assert/strict";
import { renderTex, splitTex } from "../../site/lib/tex.ts";

test("splits inline, display, bracket and <math> delimiters and keeps an unmatched $ literal", () => {
  assert.deepEqual(splitTex("Let $K_m$ be $$x$$ and \\[y\\] and \\(z\\) (\\$100) <math display=\"block\">w</math> $5"), [
    { kind: "text", src: "Let " }, { kind: "inline", src: "K_m" }, { kind: "text", src: " be " }, { kind: "display", src: "x" },
    { kind: "text", src: " and " }, { kind: "display", src: "y" }, { kind: "text", src: " and " }, { kind: "inline", src: "z" },
    { kind: "text", src: " ($100) " }, { kind: "display", src: "w" }, { kind: "text", src: " $5" },
  ]);
});

test("renders math with KaTeX and leaves no raw dollar delimiters", () => {
  const h = renderTex("Determine the smallest $m$ such that $\\{1,2,\\dots,m\\}$ works.");
  assert.match(h, /class="katex"/);
  assert.ok(!/\$/.test(h), h);
  assert.match(h, /Determine the smallest /);
});

test("text macros become tags and everything else is escaped", () => {
  assert.equal(renderTex("Two edges are {\\bf nested} and \\textbf{20.37.} \\emph{Fact:} a<b & c"), "Two edges are <b>nested</b> and <b>20.37.</b> <i>Fact:</i> a&lt;b &amp; c");
});

test("broken TeX still produces output instead of throwing", () => {
  const h = renderTex("bad $\\frac{$ here");
  assert.ok(h.length > 0 && /here/.test(h));
});
