# Novelty check: kamatchi-arumugam-distance-antimagic (2026-12-02)

Mode: novelty re-check (ORCHESTRATOR §6.2). Lab claims to check:
- (C1) every twin-free graph of order <= 10 (10,014,882 graphs) is distance antimagic;
- (C2) every twin-free tree of order <= 26 is distance antimagic.

## VERDICT

- **C1 (order <= 10): NEW** as a finite verification. The refereed frontier is order <= 8 (Simanjuntak et al., Symmetry 2021). The unrefereed frontier is order <= 9 (GitHub zach7036, Aug 2026, AI-assisted, not updated since 2026-08-13). I found no claim, refereed or not, at order 10.
- **C2 (trees <= 26): NEW** as far as I can find. No exhaustive tree computation for distance antimagic labelings exists in the literature I found. The only computations near this are for the different Hartsfield–Ringel edge-antimagic tree conjecture (Branson–Sutton–Yan, FOGA 2023, trees up to order 25). These must not be conflated with C2.
- **Status of the conjecture itself: NOT OPEN in substance. It is FALSE for large n, and this follows easily from a published result.** I found no paper that states this. The sources and derivation are below. The orchestrator must re-evaluate the ledger entry: the computations are a finite-range verification of a conjecture that is false asymptotically, not evidence toward a true theorem.

  Source: Axenovich, Caro, Yuster, "Sum-distinguishing number of sparse hypergraphs", European J. Combin. 112 (2023) 103712, arXiv:2102.02487. I read the full text (author PDF math.haifa.ac.il/raphy/papers/global-sum-dist.pdf). Neither this paper nor any of its 4 OpenAlex citers mentions distance antimagic labelings.

### Derivation 1 (open neighbourhoods; uses only ACY Lemma 2 with r = 2, a short, fully checkable union-bound proof)

1. ACY Lemma 2 (r = 2), proof read and checked line by line, gives the following. For large N, the random graph F ~ G(N,p) with p = sqrt(52 ln N / N) has whp:
   - |E(F)| ~ sqrt(13) N^{3/2} sqrt(ln N), which is about 3.6 N^{3/2} sqrt(ln N);
   - no positive-integer labeling f : V(F) -> [s] with s = floor(N^2/8) gives pairwise distinct edge sums f(u)+f(v).

   Whp F also has minimum degree about sqrt(52 N ln N). So it has no isolated vertices and no K2 components.
2. Let G = S(F) be the subdivision of F: each edge uv becomes a new vertex adjacent to u and v.
   - |V(G)| = N + |E(F)|.
   - G is twin-free. A subdivision vertex has neighbourhood {u,v}, and these are distinct for distinct edges. An original vertex has as neighbourhood the set of its incident edge-vertices. Two original vertices share this set only in a K2 component, which does not occur here. Neighbourhoods of the two kinds lie in different parts, so they are disjoint and nonempty.
3. Suppose G had a distance antimagic labeling g : V(G) -> [|V(G)|]. The weight of edge-vertex uv is g(u)+g(v), so g restricted to V(F) would be a distinguishing labeling of F with labels <= |V(G)|. This is impossible once N + 3.6 N^{3/2} sqrt(ln N) <= N^2/8, roughly N >= 8,000.

Hence twin-free graphs of order about 10^7 (rough estimate, not optimised) that are not distance antimagic exist. This is non-constructive (random). The Kamatchi–Arumugam conjecture (JCMCC 84 (2013), Conj 3.1) is false.

### Derivation 2 (via ACY's own remarks)

- ACY Corollary 1: s*(n) >= n^{2-eps} for large n. Here s*(n) is the largest label needed so that closed-neighbourhood sums distinguish vertices with distinct closed neighbourhoods. The Lemma 1 extremal graphs (clique A plus independent B joined via a hypergraph's incidences) have pairwise distinct closed neighbourhoods, modulo a degenerate edge case.
- ACY §5 remarks that sums over V \ N_G[v] are sums over open neighbourhoods in the complement.
- So for such G, the complement of G is twin-free. A distance antimagic labeling of the complement, a bijection onto [n], would give s*(G) <= n < n^{2-eps}. Contradiction.
- The same corollary directly refutes the D = {0,1} ("closed distance antimagic") case of the D-antimagic conjecture of Simanjuntak et al. (arXiv:1312.7405, Conj 3.2; Symmetry 2021).

### Caveats

- This disproof is my own derivation from published lemmas. I found it stated nowhere, so it is unrefereed. Treat it as a lab-level result that must go to the verifier and, ideally, the formalizer. The logic is short: Lemma 2's union bound is s^N * e^{-p^2 h/4} <= (N^2/8)^N N^{-2N} = o(1), and I re-checked it.
- The tree conjecture (KA Conj 3.2) is NOT affected. Sparse graphs are not touched by this argument.
- The construction says nothing at orders <= 10^6 or so. The computations C1/C2 remain consistent with it.

## CITATION(S)
- Kamatchi, Arumugam, JCMCC 84 (2013) 61–67: original conjecture (see lit_check.md).
- Simanjuntak, Nadeak, Yasin, Wijaya, Hinding, Sugeng, "Another Antimagic Conjecture", Symmetry 13 (2021) 2071: exhaustive check of order <= 8.
- zach7036/distance-antimagic-order9 (GitHub, Aug 2026, unrefereed): order 9.
- Axenovich, Caro, Yuster, Europ. J. Combin. 112 (2023) 103712 / arXiv:2102.02487: Lemma 1, Lemma 2, Corollary 1 and §5 imply the conjecture is false for large n.
- Bollobás, Pikhurko, Europ. J. Combin. 26 (2005) 607–616: the r = 2 prototype of Lemma 2. Not re-read here.
- Lladó, Miller, Period. Math. Hungar. 74 (2017): the proved tree subclass.

## QUERIES RUN (all 2026-12-02)
1. WebSearch (extended): `"distance antimagic" graphs order 10 computer verification twin-free` returned no order-10 census; the only hit was Symmetry 2021 (order <= 8).
2. WebSearch: `"distance antimagic" conjecture 2026` returned nothing new; 2603.02956 is the edge-antimagic problem.
3. WebSearch: `"distance antimagic" trees conjecture support vertex one leaf computational` returned no tree computation. It surfaced arXiv 2501.05035 ("characterize distance antimagic trees and forests") and arXiv 2610.22783 (local antimagic leaf conjecture).
4. WebFetch arxiv.org/abs/2501.05035 and arxiv.org/html/2501.05035. The characterization is for ORIENTED trees and forests: distance antimagic iff the tree is a unidirectional path. This is not the undirected conjecture, and the paper restates KA as open, verified to order 8.
5. WebFetch arxiv.org/abs/2610.22783: about local antimagic EDGE labelings. Irrelevant.
6. WebSearch: `Gallian dynamic survey graph labeling 2025 "distance antimagic" Kamatchi Arumugam conjecture` found DS6 editions up to v25 (2022) in the results. I did not open the current DS6 PDF; see Sources.
7. WebSearch (extended): `"distance antimagic" "all graphs" "order 9" OR "order 10" OR "up to 10 vertices" labeling neighbourhood sums` returned nothing beyond order 8.
8. WebSearch: `vertex labeling distinct neighbor sums bijection "point-determining" OR "twin-free" graphs every graph exhaustive search` led to the Axenovich–Caro–Yuster paper (KEY).
9. curl and pypdf text extraction of math.haifa.ac.il/raphy/papers/global-sum-dist.pdf, the full text. I read the intro, Lemma 1, Lemma 2's proof and §5.
10. WebSearch: `Axenovich Caro Yuster "Sum-distinguishing number of sparse hypergraphs"` gave the venue (EJC 112 (2023) 103712) and arXiv 2102.02487.
11. WebSearch (extended): `"distance antimagic" conjecture false OR counterexample OR disproved "sum-distinguishing" OR Bollobás Pikhurko` found no disproof in the distance-antimagic literature. arXiv 2401.00807 concerns distance MAGIC, a different problem.
12. Semantic Scholar API, citations of arXiv:2102.02487: HTTP 429 (rate-limited), not accessible.
13. OpenAlex: citers of W3128694373 (ACY). There are 4: DAM 2022, EuroComb 2023, DAM 2025 (Erdős distinct sums variants) and Graphs Combin. 2026 (connected subgraph sums). None concerns distance antimagic.
14. arXiv export API (http and https): HTTP 403 / empty, not accessible.
15. arxiv.org/search `"distance antimagic"` sorted by date returned 8 results, the newest being 2505.08134. No new 2025–2026 undirected-DA papers.
16. zbMATH Open API: `"distance antimagic"`. Titles go up to 2026 (EJGTA 2026; "(a,d)-distance antimagic labeling of 2-regular graphs containing 6-cycles", 2026; "Distance antimagic and graceful antiregular graphs", 2024). None of the titles suggests exhaustive computation or a disproof.
17. WebSearch: `"Distance antimagic and graceful antiregular graphs"` could not be located. Title only, NOT read.
18. WebSearch: `"distance antimagic" trees enumeration computer all trees up to vertices Arumugam conjecture leaves` found no tree enumeration.
19. GitHub API: search repos "distance antimagic" sorted by updated. There are only 3 repos; the zach7036 repos were last pushed 2026-08-13 and are still order 9. GitHub code search needs authentication, so it was NOT run.
20. raw.githubusercontent zach7036/distance-antimagic-research/LITERATURE_NOTES.md: still calls the conjecture open, with order 9 as the frontier, and is unaware of ACY.

## SOURCES CHECKED
- arxiv.org/abs/2501.05035 (+html): oriented-tree result only; restates KA open, order <= 8.
- arxiv.org/abs/2610.22783: local antimagic edge labeling; irrelevant.
- math.haifa.ac.il/raphy/papers/global-sum-dist.pdf (ACY): Lemma 2 plus §5 imply KA is false for large n. Does not mention distance antimagic.
- OpenAlex citers of ACY (4): no distance-antimagic connection.
- arxiv.org/search "distance antimagic": 8 papers, nothing new.
- api.zbmath.org "distance antimagic": titles only, nothing on computation or a disproof.
- GitHub zach7036 repos: order 9, unchanged since Aug 2026. ingridlnrsmgklt dataset is the graceful variant.
- Gallian DS6: NOT opened this round. The 2022 v25 and earlier PDFs are listed. The latest edition's DA section was not read, but it reports only published results, which are covered above.
- Google Scholar: no direct access. Covered indirectly by WebSearch and OpenAlex/zbMATH.
- Semantic Scholar: rate-limited.
- MathOverflow, Tao/Kalai blogs: no DA hits surfaced via WebSearch; not individually searched.

## NOTES
- The open-neighbourhood version needs twin-freeness, and S(F) gives it cleanly. Derivation 2 has a small degenerate case in which a b-vertex lies in every hyperedge and some e_i = {b}. Derivation 1 avoids it.
- Recommendation: route Derivation 1 to a verifier. Then re-scope the ledger entry. Either the result becomes "KA conjecture false (easy corollary of ACY 2023 Lemma 2) + exhaustive verification n <= 10 + trees <= 26", or the focus moves to the still-open questions:
  - the tree conjecture;
  - the smallest counterexample order;
  - the asymptotic threshold, e.g. sparse or bounded-degree graphs.
