# Literature check: Gyárfás, 3-edge-colourings of 6-chromatic graphs and a monochromatic P_3 (3 edges)

Date: 2026-11-27. Checker: literature-checker subagent.

VERDICT: OPEN (confidence med)

## Source
- This is NOT on either Cycles & Colourings list. I grepped the text of arXiv:2411.10046 (32nd C&C) and arXiv:2511.02892 (33rd C&C) and found no matching problem. The real source is AimPL "Graph Ramsey Theory", Problem 1.04 [András Gyárfás], http://aimpl.org/graphramsey/1/ (fetched with curl -k because the TLS certificate has expired). The page has no solution remark. Its only remark says the k != 3 cases follow from ex(n,P_3) <= n.
- Framework: Bialostocki–Gyárfás, arXiv:1506.04495, ask whether chi(G) >= R(H_1..H_k) forces a monochromatic H_i for acyclic H_i. Garrison, arXiv:1508.01833, calls a tuple with this property "good". Aharoni et al., arXiv:1708.07369, call the same property "nice". In their notation P4 is the path with 3 edges. In AimPL notation the same path is called P_3.

## Citations
- P. Garrison, Good graph hunting, arXiv:1508.01833 (2015). Proves P4 (3 edges) is k-good for every k != 3, using R_k(P4) = 2k+1 or 2k+2 and a Turán/majority-colour argument. On p.4 he says "The question of whether P4 is 3-good seems unique, as it evades proof by both this technique and [Section 3]". He reduces the all-triangles case to Question 1: if H is a 3-uniform, 3-regular, 3-partite, linear hypergraph, is chi'(H) <= 5? He shows this is necessary for 3-goodness but not sufficient.
- R. Aharoni, N. Alon, M. Amir, P. Haxell, D. Hefetz, Z. Jiang, G. Kronenberg, A. Naor, Ramsey-nice families of graphs, EJC 72 (2018) 29–44, arXiv:1708.07369.
  - They repeat that F2 = {P4} is k-nice for every k, "except possibly for k = 3".
  - Question 1.8 (attributed to Gyárfás, private communication): if G is the union of three triangle factors on the same vertex set, is G 5-colourable? Their notation for the maximum chromatic number of such a union is chi_3.
  - They prove 5 <= chi_3 <= 6. "We do not know which of these two bounds is tight."
  - chi_3 = 5 would follow from a Molloy–Reed conjecture (their Conjecture 2.11, via Claim 3.8). Their Theorem 1.7 settles the analogous question for r triangle factors for all r except r = 3, 6, 18, 21, 24, 30, 33, 39, 42, 51, 66 and finitely many r ≡ 2 (mod 3).
  - Lemma 1.9 shows this is equivalent to max chi' over 3-regular r-partite hypergraphs.
- S. Arndt, B. Moseley, K. Pruhs, C. Swamy, M. Zlatin, arXiv:2604.03735 (April 2026), Section on open problems: "It is conjectured that in this case [each H_i a set of vertex-disjoint triangles] a graph such as G_c can be 5-colored (see Question 1.8 in [Aharoni et al.])". So the triangle sub-question was still open in April 2026.
- A. Gyárfás, Problems close to my heart, EJC 2023 (open PDF: real.mtak.hu/162708/1/ejc40.pdf), §2.3. He says he knows of no acyclic G for which the chromatic Ramsey number differs from R(G), cites Garrison and Alon et al., and claims no resolution of the 3-colour P4 case.

## What remains open
1. The full question: does every 3-edge-colouring of a graph with chi >= 6 contain a monochromatic 3-edge path?
2. The necessary sub-question (Garrison Q1 = Aharoni et al. Q1.8, linear and edge-disjoint version): is the union of three edge-disjoint triangle factors always 5-colourable? Equivalently, is chi' <= 5 for every 3-regular, linear, 3-partite 3-graph? Since every partial Latin square embeds in a Latin square, this is also equivalent to: can every 3-plex of a Latin square be partitioned into 5 partial transversals? This last equivalence is my own observation and I found no source for it.
- If someone found a union of three triangle factors with chi = 6, that would disprove the AimPL question outright. That graph would be 6-regular and contain no K6 or K7. So a "no" answer to Q1.8 gives a counterexample, while a "yes" answer is necessary but not sufficient.

## Best known bounds and partial results
- Garrison: for every k != 3 colours, chi >= R_k(P4) forces a monochromatic P4. For 2 colours, chi >= 5 = R(P4,P4) suffices. (P4,P5) is 2-good, and P5, P6, P7 are 2-good.
- Trivial bound (my own derivation): each P4-free colour class (disjoint stars and triangles) on m vertices has at most m edges. So every subgraph of G has |E| <= 3|V|, G is 6-degenerate, and chi <= 7. If chi = 7, a 7-critical subgraph has minimum degree >= 6, so it is 6-regular, and by Brooks it is K7. But K7 would need each class to have exactly 7 edges on 7 vertices, which forces each class to be a triangle factor on 7 vertices. That is impossible because 7 is not divisible by 3. So chi(G) <= 6 always, and the whole question is whether chi = 6 can actually occur.
- Triangle-factor case: 5 <= chi_3 <= 6 (Aharoni et al.). chi_3 = 5 holds conditionally on a Molloy–Reed reducer conjecture. Cavenagh–Kuhl–Wanless proved the matching consequence: every simple 3-regular n×n×n 3-partite 3-graph has a matching of size >= 3n/5.
- Aharoni–Berger–Guo–Kotlar (arXiv:2407.08789, Combinatorica 2025) give general bounds for colouring intersections of k partition matroids, at most k·max chi(M_i), which is 9 here. That is far too weak to settle this.

## Queries run
WebSearch budget was exhausted at session start (200/200), so the 3 WebSearch calls returned nothing. Everything below used WebFetch or curl against APIs and pages, all on 2026-11-27.
1. WebSearch "3-edge-coloring chromatic number 6 monochromatic path length 3 Gyárfás" — no results (budget exhausted)
2. WebSearch "Garrison Good graph hunting ..." — no results (budget exhausted)
3. WebSearch "3-regular linear 3-partite 3-uniform hypergraph chromatic index at most 5" — no results (budget exhausted)
4. arXiv abs page 1508.01833; full PDF text extracted with pdftotext
5. AimPL graphramsey/1 (curl -k)
6. Semantic Scholar citations of arXiv:1508.01833 — 4 citing papers
7. Semantic Scholar citations of arXiv:1506.04495 — 7 citing papers
8. Semantic Scholar citations of DOI 10.1016/j.ejc.2023.103695 — 1 citing paper (Cameron–Clow 2506.19100, unrelated: path-colour problem)
9. Semantic Scholar citations of arXiv:1708.07369 — 4 citing papers (Arndt et al. 2026, Gyárfás 2023, Naia thesis, Haxell–Narins). This index may be incomplete; the citationCount request was rate-limited (429).
10. Semantic Scholar search "chromatic Ramsey number paths three colors n-chromatic graph monochromatic path" — Bucić–Khamseh and Khamseh papers on the (t-1)-chromatic Ramsey number, which is a different notion; Axenovich–Gaa–Liu 2409.07535, also different
11. Semantic Scholar search "edge coloring 3-partite 3-uniform hypergraph maximum degree" — 429, not accessible
12. Semantic Scholar search "union of three triangle factors chromatic number" — 429, not accessible
13. arXiv API au:gyarfas — full list (2010–2026), nothing relevant after 2015 except the survey
14. arXiv API abs:"n-chromatic" AND abs:Ramsey — 0908.0475, 1506.04495
15. arXiv API abs:"chromatic Ramsey" — 5 hits, none on this problem
16. arXiv API abs:"triangle factors" — 16 hits, none on colouring unions of factors
17. arXiv API all: chromatic number + monochromatic + path + 3-edge-colo* — 0 hits
18. arXiv API ti:"intersections of matroids" — found 2407.08789 (ABGK)
19. arXiv listing search "plexes latin partial transversal" — Taranenko 1709.03071, Wanless survey 0903.5142
20. arXiv listing search "triangle factors" chromatic — 0 hits
21. Google Scholar, Bing, DuckDuckGo — redirect, irrelevant results, and CAPTCHA respectively. Not accessible.
22. Full-text grep of arXiv:2411.10046 and arXiv:2511.02892 (C&C open problem lists) — problem absent

## Sources checked
- https://arxiv.org/abs/1508.01833 — Garrison. k != 3 solved; k = 3 explicitly open; Question 1 reduction.
- http://aimpl.org/graphramsey/1/ — Problem 1.04 verbatim; no solution remark.
- https://arxiv.org/abs/1506.04495 — Bialostocki–Gyárfás framework; matchings are good.
- https://arxiv.org/abs/1708.07369 — Aharoni et al. P4 still open for k = 3; Q1.8; 5 <= chi_3 <= 6; conditional on Molloy–Reed.
- http://real.mtak.hu/162708/1/ejc40.pdf — Gyárfás 2023 survey. Chromatic-Ramsey section claims no resolution.
- https://arxiv.org/abs/2604.03735 — Arndt et al. (Apr 2026) still call Q1.8 a conjecture.
- https://arxiv.org/abs/2407.08789 — ABGK matroid-intersection colouring. Bounds are too weak; no mention of triangle factors.
- https://arxiv.org/abs/1701.06451 — Haxell–Narins. Matchings in regular tripartite 3-graphs; does not address chi'.
- https://arxiv.org/abs/1509.00551 — Gyárfás–Riasanovsky–Sherman-Bennett, chromatic Ramsey for acyclic hypergraphs; not this case.
- https://arxiv.org/abs/2506.19100 — Cameron–Clow; unrelated.
- https://arxiv.org/abs/0903.5142 — Wanless transversal survey; has k-plex material, but no 5-partial-transversal question for 3-plexes.
- arXiv:2411.10046, arXiv:2511.02892 — C&C lists; the problem is not in them.
- Not accessible: Google Scholar "cited by", zbMATH, MathOverflow and blog search (no web search budget, CAPTCHAs), Semantic Scholar search (429). Cavenagh–Kuhl–Wanless was not read directly; only Aharoni et al.'s description of it was seen.

## AI-assisted claims
No search was possible (no web search). Nothing in the forward citations reached refers to an AI-assisted claim.

## Notes on tractability
- The scout's T = 0.25 is reasonable, maybe optimistic. The triangle-only sub-case alone is Aharoni et al.'s Q1.8, which a strong team (Alon, Haxell, Aharoni, ...) left open. They identified a reducer conjecture of Molloy–Reed as the natural tool. Any full proof must settle Q1.8 (linear version).
- Counterexample hunting looks like the most tractable route.
  - Triangle case: G must be 6-regular, K6-free, with chi = 6, and must be the union of 3 edge-disjoint triangle factors (equivalently, a 3-plex / 3-regular linear 3-partite 3-graph with chi' = 6). Enumerate 3-plexes of small order n (3n triangles... i.e. G on 3n vertices) and test chi(G) <= 5 with SAT. Orders up to about 10–12 look feasible via partial Latin square / 3-regular 3-partite hypergraph generation with isomorph rejection.
  - Mixed star/triangle case: there is no degree bound, but there are density limits. A 6-critical G has |E| >= ~2.8n (Kostochka–Yancey), while the P4-free cover gives |E| <= 3n. So G is nearly tight, and the colour classes must be nearly spanning (each class has about n edges: star forests with few components, or triangle factors).
  - A CEGAR SAT search over 6-critical graphs that are decomposable into 3 star/triangle forests (n <= ~14) is plausible.
  - Note the Kostochka–Yancey gap: 3n - |E| <= 0.2n + c. This gives a discharging handle for a proof attempt.
- The statement is consistent across AimPL, Garrison, and Aharoni et al. "Path of length 3" means 3 edges: P_3 in AimPL, P4 in Garrison and Aharoni et al.
