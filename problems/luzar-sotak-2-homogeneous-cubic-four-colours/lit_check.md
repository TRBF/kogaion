# Lit check: luzar-sotak-2-homogeneous-cubic-four-colours (2026-11-27)

VERDICT: PARTIALLY SOLVED. The general (non-bipartite) cubic case is OPEN (confidence med-high).

CITATION(S):
- Source: B. Lužar, R. Soták, "Homogeneous coloring of cubic graphs", Problems 5.1 and 5.2 in A. Onderko (ed.), *Open problems of the 33rd Workshop on Cycles and Colourings*, arXiv:2511.02892v1 (4 Nov 2025), Section 5, p. 6. I read the text in the PDF myself.
- Bipartite case: Rong-Xia Hao, Jianbing Liu, Federico Romaniello, "On 2-Homogeneous Colourings of Cubic Bipartite Graphs", arXiv:2611.16649v1 [math.CO], 12 Nov 2026 (12 pp.; only v1 exists as of 2026-11-27; not refereed). I read the full PDF.
- Origin of the bipartite conjecture: M. Janicová, T. Madaras, R. Soták, B. Lužar, "From NMNR-coloring of hypergraphs to homogenous coloring of graphs", Ars Math. Contemp. 12(2) (2017) 351–360 (Thm 1.2: at most 6 colours for bipartite cubic graphs; Conj. 4.1: 4 colours suffice).
- Definition source: M. Janicová, MSc thesis, UPJŠ Košice (2015).
- Related: T. Madaras, M. Šurimová, "Homogeneous colourings of graphs", Math. Bohem. 148(1) (2023) 105–115.

## Exact definitions and statement (verbatim from arXiv:2511.02892)
"A proper coloring of vertices where in the open neighborhood of every vertex exactly k colors appear is k-homogeneous coloring [1]. Clearly, a graph admits 1-homogeneous coloring if and only if it is bipartite. Much more interesting is 2-homogeneous coloring. For bipartite cubic graphs, it is known that they admit a 2-homogeneous coloring with at most 6 colors [2]. On the other hand, there are cubic graphs that do not admit a homogeneous 2-coloring; e.g., consider the graph containing as a subgraph a triangular prism with one edge of a triangle subdivided. ... we propose the following two conjectures.
**Problem 5.1** If a cubic graph admits a 2-homogeneous coloring, then 4 colors are always sufficient.
**Problem 5.2** There is a finite number of connected bridgeless cubic graphs that do not admit a 2-homogeneous coloring.
Note that the first problem appeared in [2] in a weaker version, assuming only bipartite cubic graphs."

So the definition is: a proper vertex colouring c with |c(N(v))| = 2 for every v. The number of colours is not restricted (it is not a "2-colouring"). Let χ_h^(2)(G) denote the minimum number of colours. Problem 5.1 says χ_h^(2)(G) ≤ 4 for every cubic G that has such a colouring. The lower bound χ_h^(2) ≥ 3 always holds. A 3-colour 2-homogeneous colouring of a cubic graph is exactly a fall 3-colouring (every colour class is an independent dominating set).

The 2024 list (arXiv:2411.10046, 32nd C&C) has NO homogeneous-colouring problem. I grepped the full text for "homogen" and got 0 hits. The scout's alternative source is wrong; 2511.02892 is the only source.

## What arXiv:2611.16649 proves
- Thm 1.1: every cubic bipartite G has 3 ≤ χ_h^(2)(G) ≤ 4, and K_{3,3} attains 4. This settles JMSL Conjecture 4.1 and Problem 5.1 for bipartite graphs.
- Cor 1.2: every 3-connected det-extremal cubic bipartite graph (|det B| = per B, which by McCuaig are the Heawood vertex-sums) has a fall 3-colouring, so χ_h^(2) = 3.
- Proof structure:
  - Non-det-extremal case: the total domatic number is ≥ 2 (Choi–Kwon–Park, arXiv:2609.33902). Intersect two total dominating sets with the bipartition to get 4 classes.
  - Det-extremal 3-connected case: Heawood vertex-sums and a boundary-state extension lemma.
  - Connectivity-2 case: the Labbate–Romaniello cut lemma (arXiv:2610.41950) plus Lemma 3.8. Lemma 3.8 is a general 2-edge-swap gluing lemma that holds for any graphs, not only bipartite ones.
- §4 also observes that claw-free cubic graphs other than K_4 have χ_h^(2) = 3 (Brooks), and that K_4 has no 2-homogeneous colouring.
- §4 states verbatim: "Theorem 1.1 answers this question for bipartite graphs. The claw-free case has the stronger bound of three, whereas the question remains open for general cubic graphs."
- It leaves open whether every det-extremal cubic bipartite graph of connectivity 2 has a fall 3-colouring.

## Classes settled (as of 2026-11-27)
- Bipartite cubic: ≤ 4, sharp (K_{3,3}; also a 2-connected example G* made from two K_{3,3}'s). [2611.16649, unrefereed preprint]
- 3-connected det-extremal bipartite cubic: exactly 3.
- Claw-free cubic ≠ K_4: exactly 3. K_4 admits no 2-homogeneous colouring.
- Regular bipartite of degree ≥ 4: ≤ 4 [JMSL 2017] (not cubic, for context).

WHAT REMAINS OPEN: Problem 5.1 for non-bipartite cubic graphs that are not claw-free (e.g. triangle-free non-bipartite cubic graphs, snarks, and graphs with some but not all vertices in triangles). Problem 5.2 (finitely many connected bridgeless cubic graphs have no 2-homogeneous colouring) is entirely open. No counterexample (a cubic graph needing ≥ 5 colours) has been announced anywhere I could find.

BEST KNOWN BOUNDS/PARTIAL RESULTS: For general cubic graphs I found no published upper bound on χ_h^(2) when it exists. The trivial bound is via the 2-distance chromatic number, which is ≤ 10 for cubic graphs other than Petersen, but a 2-distance colouring has 3 colours per neighbourhood and is not 2-homogeneous. So no nontrivial general upper bound is known in the literature.

QUERIES RUN (all 2026-11-27):
1. arXiv abs page fetch: arXiv:2611.16649 (WebFetch)
2. arXiv PDF fetch and pdftotext of 2511.02892 (WebFetch plus local extraction)
3. curl and pdftotext of the full 2611.16649 PDF
4. WebSearch: "2-homogeneous" colouring cubic graphs four colours
5. WebSearch: homogeneous coloring cubic graphs Lužar Soták arXiv 2026
6. WebSearch: "homogeneous coloring" graphs "exactly k colors" open neighborhood
7. WebSearch: 2-homogeneous coloring cubic graph counterexample five colours
8. WebFetch: GitHub trureturing issue #20235
9. curl, pdftotext and grep "homogen" in arXiv:2411.10046 (0 hits)
10. WebSearch: "Homogeneous colourings of graphs" Mathematica Bohemica 2023 Madaras. Then fetched the PDF from dml.cz and grepped it.
11. WebSearch: "From NMNR-coloring of hypergraphs to homogenous coloring of graphs" cited by
12. WebSearch: fall 3-colouring cubic graphs 2-homogeneous total domatic number 2026 arXiv
13. Semantic Scholar API: citations of arXiv:2511.02892 returned an empty list. Citations of 2611.16649 and a JMSL title search returned HTTP 429 (rate-limited, NOT checked).
14. arXiv API: abs:homogeneous AND abs:colouring, sorted by date. 2611.16649 is the only relevant hit.
15. arXiv API: abs:homogeneous AND abs:coloring AND abs:cubic. No relevant hits.
16. arXiv API: "fall coloring/colouring" sorted by date. Nothing relevant after 2611.16649.
17. arXiv API: id_list=2611.16649. Only v1 exists.
18. WebSearch: "homogeneous" colouring cubic graph "Problem 5.1" OR "Problem 5.2" Cycles and Colourings 2025 solved
19. WebSearch: mathoverflow cubic graph proper coloring every neighbourhood exactly two colours

SOURCES CHECKED:
- https://arxiv.org/pdf/2511.02892: verbatim Problems 5.1 and 5.2 (quoted above).
- https://arxiv.org/pdf/2611.16649: proves the bipartite case. Its §4 explicitly says the general case is open.
- https://arxiv.org/pdf/2411.10046: 32nd C&C list. It has no homogeneous-colouring problem, so the scout's alternative source is wrong.
- https://dml.cz/handle/10338.dmlcz/151530 (Madaras–Šurimová 2023): restates the bipartite ≤ 6 bound and the possible improvement to 4. It contains no non-bipartite cubic result. Note that its phrase "cubic graphs have a full homogeneity palette" is in the bipartite context.
- https://eudml.org/doc/299466: abstract only.
- https://github.com/the-omega-institute/trureturing/issues/20235 (opened 2026-10-22): registration only, with no proof or counterexample claim.
- https://www.themoonlight.io/... and ResearchGate pages: listing or summaries only. Not opened in depth.
- Semantic Scholar forward citations for 2611.16649 and the JMSL 2017 paper: NOT ACCESSIBLE (rate-limited). Google Scholar "cited by": not checked.

NOTES:
- 2611.16649 is 15 days old, unrefereed, and depends on two other very recent preprints (Choi–Kwon–Park arXiv:2609.33902 and Labbate–Romaniello arXiv:2610.41950). Treat the bipartite case as "claimed proved" until vetted. Its Lemma 2.1 argument is short and checkable, given the Choi–Kwon–Park equivalence "det-extremal ⇔ d_t = 1".
- Useful for attacking the general case:
  - Lemma 3.8 (the 2-edge-swap gluing lemma) works for arbitrary graphs. So a minimal counterexample to Problem 5.1 has no 2-edge cut whose both sides close up into 2-homogeneously colourable cubic graphs.
  - The non-bipartite analogue of Lemma 2.1 fails because properness used the bipartition.
  - In any 2-homogeneous colouring of a cubic graph, each vertex sees colour multiplicities (2,1).
- No AI-assisted claim was found. A computational counterexample search (SAT on all cubic graphs up to about 22–24 vertices) is not reported in the literature, and the scout's suggestion of doing one is new work.
- Confidence is med-high rather than high, because forward-citation tracing via Semantic Scholar/Google Scholar was blocked. However, the only paper citing the source (2611.16649) is 15 days old and states that the general case is open, and the arXiv full listing search shows nothing newer.
