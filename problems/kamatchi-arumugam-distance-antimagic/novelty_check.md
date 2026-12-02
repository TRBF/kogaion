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

---

# Novelty check, round 2: the DISPROOF (method-level search), 2026-12-02

Mode: ORCHESTRATOR §6.2, applied to the method and its key lemmas rather than the problem name.

Claim: the Kamatchi–Arumugam conjecture (JCMCC 84 (2013), Conj 3.1; AimPL graphstructureapp 1.45), that every twin-free graph is distance antimagic, is FALSE.
- Route 1: S(F) with F ~ G(N,p), plus Axenovich–Caro–Yuster (ACY) Lemma 2 at r = 2.
- Route 2: S(K_n). The n branch labels must form a weak Sidon set in [1, n + C(n,2)]. Ruzsa's bound forbids this for n >= 203.

## VERDICT: NEW (the disproof is not in the literature), but each ingredient is KNOWN

A referee will likely call this an observation or easy corollary rather than a deep theorem.

### What is KNOWN

**(K1) Distinct edge sums on K_n means a weak Sidon set.** This equivalence is folklore. It is stated explicitly in:
- Bok and Jedličková, "Edge-sum distinguishing labeling", Comment. Math. Univ. Carolin. 62 (2021) 135–149, arXiv:1804.05411. §2.8 covers complete graphs (no canonical ESD labeling for n > 3; an F_{n+1} upper bound). They note that Sidon sequences are ESD labelings of K_n with loops.
- ACY, arXiv:2102.02487, intro: B_h-Sidon sets are the distinguishing labelings of complete h-uniform hypergraphs.

**(K2) Ruzsa's weak Sidon bound,** |A| <= N^{1/2} + 4N^{1/4} + 11 (Ruzsa, Acta Arith. 65 (1993)). This is classical and quoted as such in Timmons (Integers) and Balogh–Füredi–Roy (arXiv:2103.15850). Kayll ("A note on weak Sidon sequences", Discrete Math. 2005) improves the constant 4 to about sqrt(3). With Ruzsa's constants I recomputed the threshold: the first n with n > sqrt(M) + 4M^{1/4} + 11, M = n(n+1)/2, is **n = 203**, which matches the claim. S(K_203) has 203 + 20503 = 20706 vertices. Kayll's bound may lower the threshold, but its O(1) term would need checking.

**(K3) ACY Lemma 2** (Route 1). Already recorded in round 1.

### What is NOT found anywhere

- The bridge "distance antimagic labeling of S(F) restricts to an edge-sum-distinguishing labeling of F with labels <= |V(F)| + |E(F)|" appears in no source.
- No application of it to S(K_n) or to random F appears either.
- No statement that the KA conjecture (or the D = {1} case of the Simanjuntak et al. D-antimagic conjecture) is false appears in any source checked. This includes the Gallian Dynamic Survey **29th edition, 6 Nov 2026**, whose DA section lists only positive results and restates the conjecture.
- No paper studies distance antimagic or distance irregular labelings of subdivisions of complete graphs. The only "subdivision" hits are local DA colourings of subdivided stars and bistars (arXiv:2106.01833) and plain edge-antimagic subdivisions (DAM 2024). Neither is relevant.

### Collateral consequences the lab should record (also apparently NEW)

**(a) Susanto et al. Conjecture 5.2 is refuted for D = {1}.** Source: "D-irregularity strength of a graph", Utilitas Math. 121 (2024), combinatorialpress PDF. Read Prop 2.4 and Conj 5.1/5.2. Conjecture 5.2 says: s_D(G) finite implies s_D(G) <= n. For D = {1}, s_D is the distance irregularity strength dis(G), with labels NOT required to be distinct.

Route 2 still applies, because in S(K_n) equal labels on two branch vertices u, v would give the subdivision vertices of uw and vw equal weight. So the branch labels must be distinct and weak Sidon in [1, k]. Hence dis(S(K_n)) >= (1 - o(1)) n^2, while |V| is about n^2/2. So dis(S(K_n)) > |V(S(K_n))| for large n.

The verifier should confirm the exact threshold for this non-injective version. Ruzsa's bound with N = |V| gives the same n = 203.

**(b) The general dis(G) problem.** Cichacz, Görlich and Semaničová-Feňovčíková, "Upper bounds on distance vertex irregularity strength of some families of graphs", Opuscula Math. 42(4) (2022) 561–571, prove dis(G) <= Δ(n-1)+1 for twin-free G (Thm 2.2). They conjecture dis(T) <= n only for twin-free TREES (Conj 4.3); that conjecture is untouched. No paper exhibits a twin-free G with dis(G) > |V(G)|. The S(K_n) example would be the first such example I can find.

The known lower bounds are all <= n:
- Susanto–Wijaya–Slamin–Semaničová-Feňovčíková, Opuscula 42(3) (2022): dis(G) >= max ceil((δ + sum n_j - 1)/i);
- Bong et al., AJC 69(3) 2017.

## QUERIES RUN (round 2, all 2026-12-02)
1. WebSearch (extended): `"distance antimagic" Sidon set`. No DA–Sidon link. Hits: Sidon distance-constant papers; D-antimagic oriented star forests; pseudograph "antimagic injection = Sidon set".
2. WebSearch (extended): `"distance antimagic" subdivision of complete graph`. Nothing on DA of S(K_n). Only K_n itself (DA; not inclusive DA) and antimagic (edge) subdivisions.
3. WebSearch (extended): `"distance antimagic" conjecture counterexample OR disproof OR "not distance antimagic" twin-free`. No disproof. 2401.00807 is distance MAGIC; 2610.22783 is local antimagic; 2501.05035 has C4 for a different question.
4. WebSearch (extended): `"antimagic injection" Sidon set complete graph vertex labels edge sums distinct`. Confirms K1 is folklore (Wood AJC 2002; Bok–Jedličková; Pikhurko DM 2006). No DA link.
5. WebSearch: `"distance antimagic" "subdivision" graph labeling`. Only local DA chromatic numbers of subdivided stars and bistars.
6. WebSearch (extended): `"weak Sidon" graph labeling neighbourhood sums subdivision antimagic`. Nothing relevant: 2-subdivisions of cubic graphs are (edge-)antimagic, arXiv:2608.11723.
7. WebFetch arxiv.org/abs/1804.05411, plus curl and pypdf full text of the PDF. Read §2.8 (complete graphs) and the Sidon remarks. No DA, no subdivisions.
8. OpenAlex: located IDs for Another Antimagic Conjecture (W3210154186), KA-related Simanjuntak–Wijaya (W2246775467), DA circulants (W4400205731), DA product graphs (W4285011422, W4362733353).
9. OpenAlex: citers of the five works above, about 40 papers in total, 2018–2026. Titles screened. None suggests a disproof. Abstracts pulled for 4 candidates: D-irregularity strength (2024), Graceful antimagic injection via CN (2026, no abstract available), D-antimagic via CSS (EJGTA 2025, supports the conjecture), DA for copies (JMUA 2026, positive results).
10. curl and pypdf full text of the D-irregularity strength paper (Utilitas Math 121). Found Conj 5.2 (s_D <= n). No counterexample known to its authors.
11. WebSearch (extended): `"distance irregularity strength" lower bound greater than number of vertices OR Sidon OR "subdivision of complete graph"`. No graph with dis > n.
12. WebSearch: `"D-irregularity strength" OR "distance irregularity strength" conjecture ... disproved OR counterexample`. Nothing.
13. curl and pypdf of Opuscula 42(3) 439–458 (dis with pendant vertices). Lower bounds only, all <= n.
14. OpenAlex: citers of D-irregularity (2: Sci Rep 2025 network-topology paper; STI 2026 complement/split graphs). Not relevant by title.
15. WebSearch: `"distance irregular" labeling subdivision graph "complete graph" dis(G) Sidon`. Nothing.
16. WebSearch (extended): `vertex labeling "subdivided complete graph" OR "subdivision of K_n" distinct neighbourhood sums Sidon lower bound`. Zenodo "Edge multiset dimension of subdivided complete graphs" (resolving sets, uses Sidon labels) is NOT about vertex-sum labelings; I checked the record. Otherwise ACY and Bok–Jedličková.
17. WebFetch zenodo.org/records/22928011. No DA, KA, or neighbourhood sums.
18. curl the EJC DS6 landing page, then download the current DS6 PDF (Gallian, **29th ed., 6 Nov 2026**) with pypdf full text. 104 occurrences of "distance antimagic". The DA, D-DA and local DA sections list only positive results and restate the Simanjuntak–Wijaya conjecture. No disproof, Sidon, or subdivision link.
19. arXiv listing search (by date): "distance antimagic" (11 results, newest 2505.08134), "D-antimagic", "sum-distinguishing" (20 results, newest 2511.01835, edge colourings), "weak Sidon" (3: 2609.12546, 2602.23282, 1910.08377), "irregularity strength" subdivision (0). Nothing relevant post-2025. The unquoted "distance irregularity strength" query returned physics noise and was discarded.
20. GitHub API: repo search for "distance antimagic", "distance-antimagic" and "Kamatchi". Only zach7036 (x2) and ingridlnrsmgklt are relevant, unchanged since Aug/Apr 2026. Listed zach7036's repos: no newer DA repo.
21. raw.githubusercontent zach7036/distance-antimagic-research: README, OPEN_PROBLEMS, THEOREM_LEDGER, STATUS, papers/universal README. grep for sidon|subdivi|counterex|false|disprov|refut finds no disproof. They still treat the conjecture as open with frontier order 9.
22. WebSearch: `mathoverflow label vertices 1..n distinct sums of neighbours labels graph no two vertices same neighbourhood`. No MO thread found; ACY again. arXiv 2611.34269 (Nov 2026) checked: unrelated (degree-ordered labellings).
23. WebSearch: `"distance antimagic" conjecture AI OR GPT OR Gemini OR AlphaEvolve OR Claude disproved 2026`. No AI claim about DA. Hits concern the Erdős unit distance disproof (OpenAI, May 2026) and an unrelated Jacobian claim.
24. WebSearch: `Axenovich Caro Yuster sum-distinguishing "distance antimagic" OR "D-antimagic" OR "Kamatchi"`. No link between ACY and DA anywhere.
25. WebFetch mdpi.com/2073-8994/13/11/2071/htm (Another Antimagic Conjecture). No subdivisions, Sidon, or label bounds. Open problems 1–3 concern unions. Evidence is order <= 8 only, D = {1}. (The unej repository PDF mirror returned HTML, not accessible.)
26. WebSearch: weak Sidon Ruzsa bound constants. Confirmed N^{1/2} + 4N^{1/4} + 11 (Ruzsa 1993), as quoted by arXiv:2103.15850 and Timmons; Kayll 2005 improvement.
27. Local python: threshold n with n > sqrt(M) + 4M^{1/4} + 11, M = n(n+1)/2, gives n = 203.
28. zbMATH API: "antimagic Sidon" returned 2 (Wood hypercube drawing 2006; Bok–Jedličková 2021). "distance irregularity strength" returned 20 titles, none suggesting dis > n. "distance antimagic subdivision" and "distance antimagic counterexample" returned null results / API error, so not usable.
29. Semantic Scholar API, citations of arXiv:2102.02487 (worked this time): 5 citers, all Erdős distinct-sums or connected-subgraph-sums papers. No DA.
30. zbMATH: Cichacz–Görlich–Semaničová-Feňovčíková 2022 review. Then pypdf full text of Opuscula 42(4) 561–571: Thm 2.2 dis <= Δ(n-1)+1; Conj 4.3 (trees, dis <= n). No graph with dis > n.
31. WebSearch: `"distance antimagic" "almost all graphs" OR "random graphs" OR "proof of" conjecture Kamatchi Arumugam twins`. No claimed proof (which would conflict) and no random-graph result for DA.

## SOURCES CHECKED (round 2)
- arXiv:1804.05411 / CMUC 62 (2021) (Bok–Jedličková): K1, the ESD–Sidon link for K_n. No DA, no subdivisions.
- math.haifa.ac.il/raphy/papers/global-sum-dist.pdf (ACY): K3. Read in round 1.
- combinatorialpress.com D-irregularity strength (Utilitas 121, 2024): Conj 5.2 s_D(G) <= n. Refuted for D = {1} by S(K_n) (new collateral).
- opuscula vol42/3 art 4220 (Susanto et al. 2022): dis lower bounds <= n.
- opuscula vol42/4 art 4225 (Cichacz et al. 2022): dis <= Δ(n-1)+1; tree conjecture dis(T) <= n. No dis > n example.
- EJC DS6, Gallian 29th ed. (6 Nov 2026): no disproof; conjecture listed as open.
- mdpi Symmetry 13 (2021) 2071: order <= 8; no subdivision or Sidon content.
- OpenAlex citer lists for 5 DA works and for D-irregularity: no disproof.
- Semantic Scholar citers of ACY (5): no DA.
- GitHub zach7036 docs: no disproof; order 9.
- zenodo 22928011: resolving sets in subdivided K_n. Unrelated.
- arXiv 2611.34269: unrelated.
- arXiv:2103.15850 (Balogh–Füredi–Roy), Timmons (Integers), Kayll 2005: weak Sidon bounds (K2).
- NOT accessed: Google Scholar (no direct access), the unej mirror of Symmetry paper (HTML wall), the full text of "Graceful Antimagic Injection via Combinatorial Nullstellensatz" (Aequationes Math. 2026, cites Another Antimagic Conjecture; no abstract or OA PDF found). That last paper is the one residual risk among citers. Its title suggests a positive (existence) result for injections, not a disproof, but this is UNVERIFIED.

## NOTES (round 2)
- **Statement check.** KA Conj 3.1 is "G is DA iff no two vertices have the same open neighbourhood". S(K_n) for n >= 3 is twin-free:
  - a subdivision vertex has neighbourhood {u, v}, distinct per edge;
  - a branch vertex has the n-1 edge-vertices at it as its neighbourhood, distinct per vertex;
  - the two kinds lie in different bipartition sides.

  So Route 2 refutes exactly the stated conjecture. It is fully explicit and constructive in the negative sense: no labeling exists for S(K_n) with n >= 203.
- **Route 2 is far simpler than Route 1** and gives a far smaller counterexample: 20,706 vertices versus about 10^7 for Route 1. It needs only Ruzsa 1993. It is formalizable (finite arithmetic plus Ruzsa's bound, or for a fully self-contained Lean proof, an Erdős–Turán-type counting bound with explicit constants). The orchestrator should prefer Route 2 for the write-up and formalization.
- The weights of the branch vertices are unconstrained by the argument. Only the C(n,2) subdivision-vertex weights f(u)+f(v) are used.
- The refuted statements are:
  - KA Conj 3.1 (= AimPL 1.45);
  - the D = {1} case of Simanjuntak–Wijaya / Simanjuntak et al. 2021 Conj 1;
  - Susanto et al. 2024 Conj 5.2 for D = {1}, via dis(S(K_n)) > |V|.

  The tree conjecture (KA 3.2, and Cichacz et al. Conj 4.3) is NOT affected.
- **Open after the disproof:** the smallest counterexample order. It lies between 11 (given the lab's order <= 10 verification) and at most 20,706 via S(K_203); Kayll's constant may lower the upper end. Also open: whether sparse, bounded-degree, or tree classes satisfy the conjecture.
