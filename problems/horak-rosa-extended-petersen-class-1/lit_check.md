# Lit check: horak-rosa-extended-petersen-class-1  (2026-11-27)

VERDICT: OPEN (confidence med)

CITATION(S):
- P. Horák, A. Rosa, "Extended Petersen graphs", Discrete Math. 299 (2005) 129-140, doi:10.1016/j.disc.2005.03.023 (zbMATH 2213200; MSC 05C70; zbMATH keywords: 1-factors, orthogonal double covers, Steiner systems). This is the original source of the conjecture.
- G. Hahn, "Chromatic index of extended Petersen graphs", Sect. in A. Onderko (ed.) et al., Open problems of the 32nd Workshop on Cycles and Colourings, arXiv:2411.10046 (Nov 2024). File problems24/hahn1.tex in the arXiv source. The conjecture is restated with no partial results, no notes, and no state-of-the-art section. The only bibliography entry is Horák-Rosa 2005. The section is unnumbered in the source; the scout's "Conjecture 3.1" label comes from the compiled numbering.

Exact statement (verbatim from the arXiv:2411.10046 source): "Let n = 4k+1 for some integer k >= 1, and let S ⊆ {1,...,2k} such that |S| = k. XP(2n,S) has vertex set Z_n x {1,2} and edge set {x1y1 : d(x1,y1) in S} ∪ {x2y2 : d(x2,y2) in S̄} ∪ {x1x2 : x in Z_n}, where S̄ = {1,...,2k} \ S and d(x,y) = min{|x-y|, n-|x-y|}. Extended Petersen graphs were introduced in [HorakRosa] by Horák and Rosa, who proposed the following conjecture: Every extended Petersen graph, except Petersen graph itself, is of Class 1."

WHAT REMAINS OPEN: The whole conjecture. For every k >= 2 and every k-subset S, is XP(2n,S) (a (2k+1)-regular graph on 8k+2 vertices) (2k+1)-edge-colourable? I found no post-2005 paper that proves any family of S, and none that reports computer verification.

BEST KNOWN BOUNDS/PARTIAL RESULTS:
- I could not read the original paper (ScienceDirect returned 403 or a JS challenge, and the zbMATH review is withheld for licensing). So I cannot say which S or k Horák-Rosa proved or checked by computer. They probably proved some families and small k (the keywords suggest a link to orthogonal double covers and Steiner systems, which is the likely motivation), but I have not verified this. A follow-up agent with library access should read it.
- Neither the C&C 2024 entry nor the C&C 2025 list (arXiv:2511.02892, checked by grep of the full source) gives any partial result or update. The 2025 list does not mention the problem at all.
- My own quick sanity check (naive backtracking edge colouring, saved as compute/litcheck_naive_xp.py; NOT a rigorous certificate, NOT reduced up to isomorphism):
  - k=1 (n=5): S={1} and S={2} both give the Petersen graph, and both are Class 2, as expected.
  - k=2 (n=9): all 6 S are Class 1.
  - k=3 (n=13): all 20 S are Class 1.
  - k=4 (n=17): 68 of 70 S are Class 1. For S={1,2,3,4} and S={1,2,6,7} the naive solver TIMED OUT (2M node limit). That shows a weak solver, not a counterexample. These need a real SAT solver.

QUERIES RUN (all 2026-11-27):
- WebSearch (Claude tool): "Horák Rosa "extended Petersen graphs" Discrete Mathematics 2005". REFUSED because the session web-search budget was exhausted. No general Google-style web search was possible in this check.
- WebFetch https://arxiv.org/abs/2411.10046: abstract only.
- curl arXiv e-print 2411.10046 (source tarball): got the problem text verbatim (problems24/hahn1.tex).
- curl arXiv e-print 2511.02892 (C&C 2025 source) + grep petersen/Horak/Hahn/extended Petersen: the only Petersen mention is an unrelated Ulyanov problem.
- arXiv API: all:"extended Petersen" returned 0 entries. arXiv API: all:extended AND all:Petersen AND all:class returned only irrelevant results.
- OpenAlex: search "extended petersen graphs horak rosa"; search "extended Petersen graph"; fulltext.search "extended Petersen graphs"; fulltext.search "extended Petersen graph" Horak.
- OpenAlex: filter=cites:W1974807847 (forward citations of Horák-Rosa) found 1 citer, arXiv:2411.10046.
- Crossref query.bibliographic "Horak Rosa Extended Petersen graphs Discrete Mathematics 2005": DOI confirmed, is-referenced-by-count 0.
- Semantic Scholar paper API (DOI:10.1016/j.disc.2005.03.023; citations, references): 1 citation (the C&C 2024 list).
- Semantic Scholar snippet search: "extended Petersen graph class 1 chromatic index"; "Horak Rosa extended Petersen graphs conjecture". Nothing beyond the title.
- zbMATH Open API: ti:"extended Petersen" (5 hits; 4 are unrelated Chinese "extended Petersen graph G(n,k)/P(n,k)" papers on a different object); document 2213200 (keywords/MSC); rf:2213200 (citing documents) gave no results.
- Elsevier abstract API (no key): no abstract. ScienceDirect PDF via WebFetch: 403. doi.org / linkinghub via WebFetch: redirect stub, inaccessible.
- Google Scholar via WebFetch: redirected to sgsync, not accessible. DuckDuckGo HTML and Bing via curl: blocked or no parseable results.
- Unpaywall: OA bronze only at ScienceDirect, which is inaccessible from here.

SOURCES CHECKED:
- https://arxiv.org/abs/2411.10046 (+ e-print source): conjecture restated by Hahn, no progress noted.
- https://arxiv.org/abs/2511.02892 (e-print source): problem not mentioned, no update.
- https://doi.org/10.1016/j.disc.2005.03.023: original paper. NOT ACCESSIBLE (403). Metadata only.
- https://zbmath.org/?q=an:2213200 (via API id 2213200): review withheld. MSC 05C70, keywords 1-factors / orthogonal double covers / Steiner systems.
- OpenAlex W1974807847: cited_by_count = 1 (C&C 2024).
- Semantic Scholar 8695de8d96ca6b302696a562f91ea90facd4fd8d: citationCount = 1 (C&C 2024).
- Meszka-Nedela-Rosa-Škoviera, "Decompositions of complete graphs into circulants", DM 339 (2016), doi:10.1016/j.disc.2016.04.009: same author circle. It does not cite Horák-Rosa per OpenAlex, and its abstract was unavailable.
- Plummer, "Graph factors and factorization 1985-2003: a survey", DM 2006: does not reference Horák-Rosa per OpenAlex referenced_works.
- Chinese "extended Petersen graph" papers (J. Lanzhou Univ. 2005; Math. Pract. Theory 2011; etc.): a DIFFERENT object (P_{n,k} with u_i u_{i+1}, u_i v_i, v_i v_{i+k}). Irrelevant.
- AI-assisted claims (AlphaEvolve/GPT/etc.): none found. Searches were limited because WebSearch was unavailable.

NOTES:
- The scout statement matches the source. The graphs are (2k+1)-regular, not cubic, so "Class 1" means chromatic index 2k+1. Only k=1 is cubic, and both choices of S there give the Petersen graph. The caller's framing as "3-edge-colourable cubic" is wrong for k >= 2.
- The outer layer is Circ(n,S) and the inner layer is Circ(n,S̄). Their union is K_n, so the two layers decompose K_{4k+1} into two 2k-regular circulants joined by a perfect matching.
- Isomorphisms: XP(2n,S) ≅ XP(2n,S̄) (swap the layers), and XP(2n,S) ≅ XP(2n, aS) for a in Z_n^* (distances reduced to {1..2k}). This shrinks the search space a lot.
- The literature footprint is tiny: 1 forward citation in 21 years. It is very plausible that nobody has published a systematic computer check. An exhaustive SAT check for k up to ~10 (C(20,10) = 184756 subsets before symmetry; ~80-vertex, 21-regular instances) is cheap and would apparently be new. The caveat is that the original paper may contain small-k verification, and I could not access it.
- Confidence is only med because the primary source was inaccessible and general web search was unavailable. The forward-citation trace (OpenAlex, S2, Crossref, zbMATH) is consistent and shows no resolution.
