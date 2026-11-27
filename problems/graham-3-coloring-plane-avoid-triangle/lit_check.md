# Lit check: TOPP Problem 58 (Graham, $50): 3-coloring the plane to avoid a monochromatic congruent triangle

Checked 2026-11-27 by lit-checker.

```
VERDICT: OPEN (confidence med-high)
```
No source claims to settle it either way. Nobody has a 3-coloring that works for every triangle, and no triangle is known to be 3-Ramsey in E^2 (no triangle is known to force a monochromatic congruent copy in every 3-coloring of the plane). The TOPP entry was last revised on 15 Aug 2004 and still says "Open". Every source from 2025 to Nov 2026 that I read, including the ICML 2025 paper and arXiv papers from Nov 2026, still treats Graham's 3-color conjecture as open. The confidence is "med-high" and not "high" because my WebSearch budget ran out partway through. Forward citations were traced through the Semantic Scholar API and the arXiv API, but I could not run Google Scholar "cited by" or a second round of general web searches.

## Exact statement

- **TOPP P58** (GitHub source `edemaine/topp/Problems/P.000058`, verbatim): "For any (planar) triangle $T$, is there is a $3$-coloring of the (infinite) plane with no monochromatic copy of $T$? We imagine **congruent** copies of $T$ moved around the plane via rigid motions... Note that the coloring in the question may depend on the given triangle $T$."
  - Origin: Ron Graham, MSRI, August 2003.
  - Status: "Open. Ron Graham conjectures that the answer is YES for all triangles."
  - Reward: $50.
  - Entry revision history: J. O'Rourke, 15 Aug 2004. The GitHub commits from Oct 2020 are only format conversions. No GitHub issue touches P58.
- **Graham–Tressler, "Open problems in Euclidean Ramsey theory"** (in Soifer (ed.), *Ramsey Theory: Yesterday, Today, and Tomorrow*, Birkhäuser 2011, pp. 115–120; the ronspubs PDF). The TOPP page cites Graham, *Geombinatorics* XIII(4) 2004, 165–177, which is probably an earlier version of the same paper; I did not access that version.
  - Conjecture 2 (verbatim): "For any triangle $T$, there exists a 3-coloring of $E^2$ without a monochromatic copy of $T$."
  - "Copy" means a member of Cong(X), so the question is about **congruence, not similarity**.
  - **Degenerate triangles are not excluded.** The same paragraph presents a new 3-coloring (half-open hexagons of diameter 2a) that avoids "the degenerate triangle with sides a, a, 2a" as progress on Conjecture 2.
  - The paper also says: "the 3-coloring by alternating half-open strips avoids a large class of triangles, but not all."
  - Conjecture 1 (the 2-color companion, from EGMRSS): for every non-equilateral T, $E^2 \xrightarrow{2} T$.
- A related formulation, Aichholzer–Perz (EuroCG 2019) Problem 1: the smallest c such that every T has a c-coloring avoiding it. Mirror images count as copies, which is the same as congruence. Their framing is "c ∈ {3,…,7}", and they note that Graham conjectured c = 3.

## Citations (key)
- Graham, R. & Tressler, E., *Open problems in Euclidean Ramsey theory*, 2011. https://mathweb.ucsd.edu/~ronspubs/10_14_euclid.pdf
- Erdős, Graham, Montgomery, Rothschild, Spencer, Straus, *Euclidean Ramsey Theorems I* (JCTA 14, 1973), *II* and *III* (Coll. Math. Soc. J. Bolyai 10, 1975).
- Shader, *All right triangles are Ramsey in E^2*, JCTA 20 (1976).
- Jelínek, Kynčl, Stolař, Valla, *Monochromatic triangles in two-colored plane*, Combinatorica 29 (2009). arXiv math/0701940
- Aichholzer & Perz, *Triangles in the colored Euclidean plane*, EuroCG 2019 (paper 10), and D. Perz's TU Graz master's thesis.
- Mundinger, Zimmer, Kiem, Spiegel, Pokutta, *Neural Discovery in Mathematics: Do Machines Dream of Colored Planes?*, arXiv:2501.18527 (v3, 5 Jun 2025), ICML 2025. Code: github.com/ZIB-IOL/neural-discovery-icml25
- Currier, Moore, Yip, *Any two-coloring of the plane contains monochromatic 3-term arithmetic progressions*, arXiv:2402.14197, Combinatorica 44 (2024).
- Rauch-Müller & Sagdeev, *Monochromatic or rainbow triangles in the triangular lattice*, arXiv:2611.13066 (9 Nov 2026).
- Hoff, Hu, Liu, *Euclidean Ramsey Theory for Lines and Finite Configurations*, arXiv:2611.14131 (10 Nov 2026).

## Best known results

### (A) Triangles known to be avoidable with 3 colors (Graham's "YES" side, proved case by case)
- **Equilateral triangles** are avoidable even with 2 colors: half-open strips whose height equals the altitude.
- **Zebra 3-coloring** (Aichholzer–Perz Thm 3.1). Normalize so the longest side AB = 1 and BC ≤ AC. Every such triangle with AC ≤ 2·h_C is avoided by 3 half-open strips of height h_C. This covers the "near-equilateral" region.
- **Aichholzer–Perz Thm 3.2.** Non-obtuse normed triangles with BC above a threshold depending on k are avoided by a k-strip zebra coloring, for 2 ≤ k ≤ 6. The k = 3 case gives a second 3-color region. The extracted formula was garbled in my copy, so I have not pinned the exact threshold.
- **Mundinger et al. 2025.** They proved new stripe colorings that extend the 3-, 4- and 5-color regions; see their Fig. 4, which also corrects an error in Aichholzer–Perz Fig. 7. The new regions are given as figures only, with no closed-form list.
- **Degenerate (a, a, 2a)** (three equally spaced collinear points): avoided by Graham–Tressler's hexagonal 3-coloring.
- Graham–Tressler say the strip 3-coloring avoids "a large class of triangles, but not all."

### (B) Upper bounds for the worst triangles
- 7 colors suffice for every triangle (from χ(E^2) ≤ 7).
- 6 colors are known only for "almost all" triangles (Aichholzer–Perz: normed triangles with AC ≤ 0.992076, or with BC above a threshold). For **near-isosceles triangles with a short base**, 7 is still the best known. Mundinger et al. shrank the 7-color region but did not remove it.
- So even "c ≤ 6" is open, and c = 3 is very far from what has been proved.

### (C) Triangles known to be 3-Ramsey (forced in every 3-coloring of E^2)
- **None known.** I found no paper claiming $E^2 \xrightarrow{3} T$ for any triangle T, degenerate or not.
  - The best known lower bound for Graham's question is still the 2-color one: some triangles are 2-Ramsey. Aichholzer–Perz say this explicitly: "Surprisingly, this example constitutes the best known lower bound".
  - Mundinger et al. 2025 found only **numerical evidence against** 3 colors. In their sampled neural-network colorings, more colors were consistently needed when one side → 0 and the other → 1 (with sides 1, a, b: a → 0, b → 1, which approaches the Hadwiger–Nelson degenerate case). They did not prove that any triangle is 3-Ramsey.
- Closest proved 3-color result: Hoff–Hu–Liu 2026 show $E^2 \to (\ell_2, \ell_2, \ell_3)$. In every 3-coloring of the plane, either one of two designated colors has a unit-distance pair, or the third color contains a unit 3-AP. This is an off-diagonal result and does not give a 3-Ramsey triangle.
- In the other direction, EGMRSS show $E^d \not\to (\ell_4,\ell_4,\ell_4)$, and Currier–Moore–Yip show $E^d \not\to (\ell_3,\ell_3,\ell_8)$.

### (D) Triangles known NOT to be 3-Ramsey
These are exactly the triangles in (A): all equilateral triangles, the near-equilateral zebra region, the Mundinger/Aichholzer–Perz regions, and degenerate (a, a, 2a).

Every collinear "triangle" (degenerate case) avoids being Ramsey in any dimension (EGMRSS I; Straus gives 16 colors). That fact says nothing about 3 colors in the plane.

### (E) The 2-coloring companion (EGMRSS conjecture; Erdős #173; Graham–Tressler Conj. 1)
Known 2-Ramsey triangles in E^2:
- all right triangles (Shader 1976);
- the 30-60-90 triangle and several other families (EGMRSS III);
- many families in Jelínek–Kynčl–Stolař–Valla 2009, which also proves the full conjecture when one color class is open and the other closed, and shows that infinitely many 2-colorings avoid an equilateral triangle;
- the degenerate unit 3-AP, i.e. (1, 1, 2) (Currier–Moore–Yip 2024, computer-assisted);
- triangles with a √(7/3) ratio between two sides (Rauch-Müller–Sagdeev, Nov 2026).

The conjecture is open in the mainstream literature. erdosproblems.com/173 was last edited 16 Oct 2025, shows no proof claims, and its forum comment of 15 Feb 2026 (A. Sagdeev) lists the references above.

**Unvetted claim:** github.com/plasma-ai/erdos-173 (16–17 Oct 2026) claims an AI-generated (GPT-6 Astra + Claude Opus 5.5) Lean 4 proof of the full Erdős #173 statement. Per its README, review was internal and AI-graded only, and did not cover the Lean or blueprint. No human or peer acceptance found. It is not reflected on erdosproblems.com. Rauch-Müller–Sagdeev (9 Nov 2026) still call the conjecture open. Even if correct, it is about 2 colors only and does not settle P58.

## What remains open
- Is c = 3 for all triangles (Graham), or does some triangle force a monochromatic copy in every 3-coloring?
- Weaker open questions: is c ≤ 6? Is there a 3-coloring for near-degenerate triangles such as sides (1, ε, ≈1)?
- No triangle is known to need ≥ 4 colors.

## Queries run (all 2026-11-27)
1. WebFetch topp.openproblem.net/p58: statement, status Open, last update 15 Aug 2004.
2. WebSearch: "3-coloring plane monochromatic triangle Euclidean Ramsey every triangle 2025"
3. WebSearch: "arXiv 2501.18527 Neural discovery in mathematics colored planes"
4. WebFetch arxiv.org/html/2501.18527v3, plus curl/pdftotext of the full PDF; read the triangle sections 1, 4.4 and App. E.
5. WebFetch + pdftotext of the Aichholzer–Perz EuroCG'19 PDF.
6. curl/pdftotext of Graham–Tressler (ronspubs 10_14_euclid.pdf).
7. WebSearch: "\"every 3-coloring of the plane\" monochromatic triangle congruent"
8. WebSearch: "SAT solver three-coloring plane monochromatic congruent triangle Graham conjecture counterexample finite point set"
9. WebSearch: "erdosproblems.com triangle colouring plane monochromatic congruent copy Euclidean Ramsey"
10. curl erdosproblems.com/173 and forum/thread/173; WebFetch github.com/plasma-ai/erdos-173.
11. curl erdosproblems.com/tags/ramsey theory and tags/geometry, grepped for plane colourings: no 3-colour triangle entry exists.
12. Semantic Scholar API forward citations of arXiv:2501.18527 and arXiv:2402.14197.
13. arXiv API abstracts: 2404.19233, 2611.12360, 2611.14131, 2606.17194, 2402.12567, 2512.15516, 2611.13066, 2611.23097, 2604.15466, 2610.12301, 1507.02727.
14. arXiv API searches: abs:"Hadwiger-Nelson"; abs:monochromatic AND triangle AND plane AND color*; abs:"Euclidean Ramsey" and abs:"three colors"+triangle+plane, which returned empty, probably because of rate limiting.
15. WebFetch/curl arxiv.org/html/2611.14131: OpenAI HN citation; 3-color line results.
16. gh api edemaine/topp: P.000058 source, commit history, issues.
17. StackExchange API (MathOverflow): "monochromatic triangle three colors plane", "Graham triangle 3-coloring plane", "Euclidean Ramsey triangle". Only MO 33832, which is about 2 colors.
18. Two further WebSearches (OpenAI Hadwiger-Nelson; "Graham conjecture three colors ... 2026") were refused because the session's WebSearch budget was used up.

## Sources checked
- topp.openproblem.net/p58 and GitHub P.000058: Open; unchanged since 2004.
- Graham–Tressler PDF: Conj. 2 verbatim; includes degenerate triangles; (a, a, 2a) 3-coloring; "strips avoid many but not all".
- Aichholzer–Perz EuroCG'19: 3-color zebra region near equilateral; 6 colors for almost all; 7 still needed near isosceles triangles with a short base; the best lower bound is the 2-color one.
- arXiv:2501.18527 (Mundinger, Zimmer, Kiem, Spiegel, Pokutta; ICML 2025): new proved stripe colorings that enlarge the 3–5 color regions; numerical evidence only against Graham's conjecture for (1, a→0, b→1). They credit A. Sagdeev for suggesting the triangle variant.
- erdosproblems.com/173 and its forum: 2-color version, open, no proof claims; no 3-color entry on the site.
- github.com/plasma-ai/erdos-173: AI Lean proof claim for the 2-color #173; not independently vetted; irrelevant to 3 colors.
- arXiv:2611.13066 (Rauch-Müller–Sagdeev, Nov 2026): proves 2-color EGMRSS for √(7/3)-ratio triangles; treats the conjecture as open.
- arXiv:2611.14131 (Hoff–Hu–Liu, Nov 2026): $E^2\to(\ell_2,\ell_2,\ell_3)$. Cites "OpenAI, The Euclidean plane is not five-colorable, preprint, Sept 23 2026" (χ(E^2) ≥ 6). I did not access that preprint. It does not imply anything about triangles directly.
- arXiv:2404.19233, 2611.12360, 2606.17194, 2402.12567: off-diagonal progressions (ℓ_r, ℓ_s), including some 3-color non-Ramsey results; nothing on 3-Ramsey triangles.
- arXiv:2512.15516 (Axenovich–Liu–Sagdeev): χ_H(R^n) for graphs; not triangles-as-congruent-sets in 3 colors.
- arXiv:2510.11638, 2508.02465, 2404.11454, 2607.11782: canonical (monochromatic-or-rainbow) Ramsey; a different problem.
- arXiv:2610.12301 (Davies): measurable vs. ordinary chromatic number; not triangles.
- arXiv:2611.23097: density of sets avoiding a unit equilateral triangle; not colorings.
- MathOverflow 33832: 2-color version only.
- **Not accessed:** Graham's Handbook of DCG chapter (2004/2017); the Geombinatorics 2004 paper; EGMRSS II/III originals (relied on secondary summaries); the OpenAI χ ≥ 6 preprint; Google Scholar "cited by" for Aichholzer–Perz and Graham–Tressler; Perz's thesis in full.

## Notes for tractability and the exact statement
- **Congruent, degenerate allowed, coloring may depend on T, arbitrary (non-measurable) colorings.** A NO answer for one T is a finite point set with no 3-coloring avoiding monochromatic copies of T, by de Bruijn–Erdős compactness, so it can be certified with a SAT solver. No such SAT search for 3 colors and triangles appears in the literature I found.
- The scout's summary is mostly right, but one point needs correcting. Mundinger et al.'s "evidence against" is purely numerical: the networks failed to reach a low conflict rate. It is not a proof, and it points at a region where 7 colors are still the best proved bound. The targets would be near-degenerate triangles with sides (1, small, ≈1). Note that these converge to the Hadwiger–Nelson degenerate case (1, 0, 1).
- The new χ(E^2) ≥ 6 claim (OpenAI, Sept 2026, per Hoff–Hu–Liu) and de Grey/Heule's 5-chromatic unit-distance graphs concern the degenerate limit only. Turning them into a 3-Ramsey triangle would need a genuinely new idea: a monochromatic unit pair does not force a nearby third point of the same color.
- TOPP has not been updated since 2004, so its "Open" status gives little evidence on its own. The evidence for openness comes from the 2025–2026 papers above, which still treat Graham's question as open and know of no 3-Ramsey triangle.
