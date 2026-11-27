# Lit check: kardos-strong-6-edge-colouring-truncated-cubic

Date: 2026-11-27. Checker: lit-checker agent.

```
VERDICT: OPEN (confidence med) -- for the simple-base version  "chi'_s(T(G)) = 6 for every (connected) simple cubic G".
         The first formulation (every diamond-free claw-free cubic graph is strongly 6-edge-colourable) is SOLVED NEGATIVELY
         (Tanwar, arXiv:2607.23462), as is the loopless-multigraph reading of the second formulation.
         Kardoš has clarified (private communication, reported by Labbate-Romaniello) that the INTENDED version assumes G bridgeless.
```

## CITATION(S)

- **Original source.** F. Kardoš, "Strong edge coloring of claw-free cubic graphs", Problem 4.1 (Section 4, p. 5) in
  J. Barát, Z. Dvořák, P. Haxell, F. Kardoš, B. Lužar, A. Onderko, J. Rajník, R. Soták, N. Ulyanov,
  *Open problems of the 33rd Workshop on Cycles and Colourings* (Nový Smokovec, 31 Aug - 5 Sep 2025),
  arXiv:2511.02892v1 (4 Nov 2025). Verbatim:
  > Problem 4.1 Is it true that every diamond-free claw-free cubic graph is strongly 6-edge-colorable? In other words, is it true that χ′s(T(G)) = 6 for every cubic graph G?

  Context given there: Lv-Li-Zhang (Graphs Combin. 38 (2022) 63): claw-free subcubic ≠ prism ⇒ χ'_s ≤ 8; Lin-Lin (Graphs Combin. 39 (2023) 58, arXiv:2207.10264): ≤ 7, tight infinite family, all containing diamonds; Han-Cui (J. Appl. Math. Comput. 69 (2023) 2503-2508): truncated prisms are strongly 6-edge-colourable.
  NOT in the 32nd C&C list (arXiv:2411.10046) -- checked, no strong-colouring/truncation problem there.

- **Counterexample to first formulation.** Kanishk Raj Tanwar, "A diamond-free claw-free cubic graph with strong chromatic index 7",
  arXiv:2607.23462v1 (26 Jul 2026), 7 pp., ancillary verify.py. Found with assistance of "OpenAI GPT-5.6 Sol Pro"; proof is a short hand-checkable forcing argument (I read it; it is correct as far as I checked: 6-clique {x,u,v,w,y,z} around triangle B, then r→x, s→v, t→u, q→w, {m,n}={y,z}, p has no colour).
  - H = two copies of a 9-vertex gadget Q (three triangles A,B,C with connecting edges a0b0, a1c0, b1c1, b2c2) joined by a bridge; 18 vertices, χ'_s(H)=7, ω(L(H)^2)=6.
  - H = T(M), M a loopless cubic multigraph on 6 vertices with two double edges B_iC_i and a bridge A1A2. H is the truncation of NO simple cubic graph (triangle decomposition unique).
  - Claims minimality: every connected diamond-free claw-free cubic graph on <18 vertices other than the prism is strongly 6-edge-colourable (only T(K4) and T(4-cycle with two opposite edges doubled) at 12 vertices).
  - Explicitly states: "The narrower version restricted to truncations of simple base graphs remains open" -- i.e. χ'_s(T(G)) = 6 for every simple cubic G.
  - Also: Tutte 8-cage (not a truncation) has χ'_s = 7, so truncation structure matters.

- **Partial positive results.** Domenico Labbate, Federico Romaniello, "Strong edge-colourings of truncations of cubic graphs",
  arXiv:2610.41950 (v1 30 Oct 2026, 26 pp.; v2 12 Nov 2026, 23 pp.).
  - Thm 1.1: G connected loopless cubic BIPARTITE multigraph ≠ 3-bond M0 ⇒ χ'_s(T(G)) = 6.
  - Thm 1.2: G connected loopless BRIDGELESS cubic CLAW-FREE multigraph ≠ M0 ⇒ χ'_s(T(G)) = 6.
  - Cor 4.11: if a simple cubic G0 (not nec. connected) has a vertex partition into triangles, χ'_s(T(G0)) = 6; hence χ'_s(T(T(Q))) = 6 for EVERY loopless cubic multigraph Q, including bridged/disconnected Q.
  - Reports: "Kardoš subsequently clarified in a private communication [12] that the intended formulation includes the hypothesis of bridgelessness", giving the question "Does every connected simple bridgeless cubic graph G satisfy χ'_s(T(G)) = 6?"
  - Notes Tanwar's H has a bridge and parallel edges in its base, so refutes neither the bridgeless version nor the simple-base version.
  - Concluding remarks (v2): "Beyond the bipartite and claw-free classes, the multigraph form of Kardoš's question remains open: Does every connected loopless bridgeless cubic multigraph G ≇ M0 satisfy χ'_s(T(G)) = 6?" (v1 abstract was simple-only; v2 extended to multigraphs.)
  - Useful tool: Lemma 2.1 local-state/port-signature compatibility criterion (colouring c of E(G) proper, bijections h_v; condition I_u ∩ I_v ⊆ {h_u(e), h_v(e)}); Lemma 2.2 gluing across 2-edge-cut-type switches.

## WHAT REMAINS OPEN

1. Literal simple version (Tanwar's "narrower version"): is χ'_s(T(G)) = 6 for every connected simple cubic G? Uncovered cases: simple G that is not bipartite and not (bridgeless and claw-free), and not itself a truncation (Cor 4.11). In particular EVERY simple cubic G with a bridge that has no triangle-partition is uncovered (bipartite cubic graphs are bridgeless automatically).
2. Intended (Kardoš-clarified) version: connected simple BRIDGELESS cubic G, non-bipartite and with a claw (e.g. Petersen graph, generalized Petersen graphs, snarks, most 3-connected graphs) -- open.
3. Multigraph bridgeless version (Labbate-Romaniello's stated open question) -- open.

Note: with bridges allowed, the multigraph version is false (Tanwar). For simple bridged G nothing is known either way; the Tanwar obstruction is driven by a digon (double edge B–C) in the base, which a simple base lacks, so a simple bridged counterexample is plausible but not implied.

## BEST KNOWN BOUNDS / PARTIAL RESULTS

- Lower bound 6 is TRIVIAL for every cubic (multi)graph G: the 3 edges of a canonical triangle plus the 3 external edges at its ports are pairwise in strong conflict (K6 in L(T(G))^2). (Stated in Labbate-Romaniello eq. (2.1); Tanwar Lemma 1 is the same observation.)
- Upper bound 7 for all T(G) except the prism (= T(3-bond)): Lin-Lin 2023 (claw-free subcubic ≠ prism ⇒ χ'_s ≤ 7). So the question is 6 vs 7.
- = 6 for: prisms (Han-Cui 2023); bipartite G; bridgeless claw-free G (incl. multigraphs); G = T(Q) for any Q (double truncations); all multigraph bases on ≤ 4 vertices (Tanwar computation).
- = 7 for the bridged multigraph base M of Tanwar (18-vertex T(M)), which is minimal among non-prism examples.

## DEFINITIONS (pin-down)

- Truncation T(G) (Kardoš; Labbate-Romaniello): vertex (v,e) for each incidence of v with edge e; the 3 vertices at v form a triangle; each edge uv of G becomes edge (u,e)(v,e). "Replacing each vertex by a triangle" = truncation; same thing. NOT the line graph (L(G) of cubic G is 4-regular) and not the "medial"/inflation of a different kind. T(G) is cubic, claw-free, and diamond-free; conversely every diamond-free claw-free cubic graph is T(M) for a unique loopless cubic multigraph M (contract the triangles) -- except the convention subtlety: for simple cubic graphs, "diamond-free" as subgraph vs induced differs only for K4 (L-R footnote 1).
- Strong edge colouring: proper colouring of L(G)^2 (edges adjacent or joined by an edge get distinct colours).
- The "in other words" equivalence in Problem 4.1 holds only if "cubic graph" means loopless multigraph; then the problem is false via Tanwar (and trivially via the prism = T(3-bond), χ'_s = 9).

## QUERIES RUN

All on 2026-11-27.
- WebSearch: "strong chromatic index truncation cubic graph Kardoš 2026" -- NOT EXECUTED (session web-search budget of 200 exhausted by other agents).
- WebSearch: "\"diamond-free\" \"claw-free\" cubic \"strong edge\" 6-edge-colorable truncation simple" -- NOT EXECUTED (same reason).
- arXiv API id_list: 2607.23462, 2610.41950, 2511.02892, 2411.10046, 2611.16649, 2607.25198 (metadata+abstracts).
- arXiv API search (sorted by date, desc):
  - abs:"claw-free" AND abs:"strong chromatic index" → 2610.41950, 2607.23462, 2207.10264 only.
  - abs:"diamond-free" AND abs:"claw-free" → 2607.25198 (packing colouring, unrelated), 2607.23462, 2603.01967, 2601.06918, 2209.03931 (unrelated).
  - abs:Kardos AND abs:strong → 2607.23462 only.
  - abs:truncation AND abs:"strong edge" → 2607.23462 only.
  - abs:"truncated" AND abs:"strong edge" → 2607.23462 only.
  - ti:"strong edge" AND ti:cubic → 2610.41950, 2112.01443 (unrelated, 2021).
  - abs:"strong chromatic index" AND abs:cubic → 2610.41950, 2607.23462, 2410.01049, 1804.06036 (older/unrelated).
  - abs:truncation AND abs:"strong chromatic index" → failed repeatedly (HTTP 429 rate limit); covered by the other truncation queries.
- Semantic Scholar API forward citations ("citations" endpoint):
  - arXiv:2511.02892 (C&C 2025 list) → none indexed.
  - arXiv:2607.23462 (Tanwar) → only 2610.41950.
  - arXiv:2610.41950 (Labbate-Romaniello) → only 2611.16649 (Hao-Liu-Romaniello, 2-homogeneous colourings of cubic bipartite graphs; unrelated to this question).
  - arXiv:2207.10264 (Lin-Lin) → 2610.41950, 2607.23462, 2511.02892, Chen-Tan-Zhang 2025 (rich-neighbor edge-colorings), Han-Cui 2023, Chen et al. DM 2026 ((1,2^5)-packing edge-colourings), DAM 2025 rich-neighbor -- none resolve the question.
  - DOI:10.1007/s12190-023-01847-x (Han-Cui) → 2610.41950, 2607.23462, 2511.02892 only.

## SOURCES CHECKED

- https://arxiv.org/abs/2511.02892 (PDF read) -- Problem 4.1 verbatim, Kardoš, C&C 2025; only Han-Cui cited as progress.
- https://arxiv.org/abs/2411.10046 (PDF read) -- 32nd C&C list; this problem not present.
- https://arxiv.org/abs/2607.23462 (full PDF read) -- 18-vertex counterexample to first formulation; base is a multigraph with a bridge; simple-base version explicitly left open.
- https://arxiv.org/abs/2610.41950 v1 and v2 (v2 read in full for intro/conclusions; diffed with v1) -- bipartite and bridgeless claw-free bases settled; double truncations settled; Kardoš's clarification that bridgeless is intended; bridgeless (multi)graph question stated open.
- https://arxiv.org/abs/2611.16649 -- only forward citation of 2610.41950; homogeneous colourings, irrelevant.
- https://arxiv.org/abs/2607.25198 -- (1,1,2,3)-packing colouring of diamond-free claw-free cubic graphs; irrelevant to strong edge colouring.
- https://arxiv.org/abs/2207.10264 -- Lin-Lin, upper bound 7 (abstract/metadata only).
- Semantic Scholar API (citations endpoints above).
- NOT ACCESSED: Google Scholar "cited by", zbMATH, MathOverflow, general web search (budget exhausted). Forward citations therefore rely on Semantic Scholar + arXiv listing search, which index arXiv within days; a preprint from the last ~1-2 weeks could be missed.

## NOTES

- Statement ambiguity is the main issue. Three distinct questions:
  (A) all diamond-free claw-free cubic graphs → FALSE (prism trivially; Tanwar non-trivially).
  (B) T(G) for simple cubic G (literal second formulation, Tanwar's surviving version) → OPEN.
  (C) T(G) for simple bridgeless cubic G (Kardoš's intended version per L-R) → OPEN; L-R also pose the bridgeless multigraph version.
  The project statement.md should say which one is targeted. A counterexample in (B) with a bridge would NOT answer Kardoš's intended (C); a proof for (C) would not settle (B).
- Smallest uncovered cases: all simple cubic graphs on 4 and 6 vertices (K4, prism, K_{3,3}) are covered; already on 8 vertices there are uncovered bridgeless bases (e.g. the Wagner graph / Möbius ladder M8: non-bipartite, triangle-free hence has claws), then Petersen etc.; smallest simple cubic graph with a bridge has 10 vertices (T: 30 vertices). Exhaustive SAT over simple cubic G up to ~20-22 vertices (T up to 66 vertices, 99 edges, 6 colours) is very cheap and nobody reports having done it -- Tanwar's computation only went to 12-vertex truncations (≤4-vertex bases), and L-R report no computation. This is a strong, low-cost first step.
- Labbate-Romaniello's Lemma 2.1 reduces the problem to choosing a proper 6-edge-colouring-like assignment c on E(G) plus bijections h_v with I_u ∩ I_v ⊆ {h_u(e), h_v(e)} -- a compact CSP for computation.
- AI involvement: Tanwar's counterexample was found with GPT assistance; the argument is short and I verified it by reading.
