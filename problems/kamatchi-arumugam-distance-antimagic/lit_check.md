# Literature check: Kamatchi–Arumugam distance antimagic conjecture (date 2026-11-27)

VERDICT: OPEN (confidence med-high). General conjecture unresolved. Peer-reviewed exhaustive frontier: order <= 8 (Simanjuntak et al., Symmetry 2021). Unrefereed public frontier: order <= 9 (GitHub zach7036, Aug 2026, AI-assisted, with certificates). I found no claim, refereed or not, covering order >= 10.

## CITATION(S)
- ORIGINAL: N. Kamatchi, S. Arumugam, "Distance antimagic graphs", J. Combin. Math. Combin. Comput. **84** (2013) 61–67. I read the scanned PDF myself (combinatorialpress.com, vol-084-paper 6). Conjecture 3.1 on p.66 reads: "A graph G is distance antimagic if and only if N(u) != N(v) for any two distinct vertices u,v in V(G)." p.67 adds Conjecture 3.2 (trees: T is distance antimagic iff every support vertex has exactly one leaf) and Problem 3.3 (G+K1, G+K2, G□K2). Several later papers (Symmetry 2021, AIMS 2024) cite this as volume "64". That is a typo; the correct volume is 84.
- Restated as Conjecture 3.1 in Simanjuntak–Wijaya, arXiv:1312.7405 (2013). That paper also states the D-distance generalisation (Conj. 3.2).
- R. Simanjuntak, T. Nadeak, F. Yasin, K. Wijaya, N. Hinding, K.A. Sugeng, "Another Antimagic Conjecture", Symmetry 13 (2021) 2071, doi:10.3390/sym13112071. **This is the source for "verified to order 8"** (Section 2, Table 1, Theorem 1). Method: C++ code with exhaustive permutation search on nauty geng output, all graphs including disconnected ones. Code: github.com/fuadyasin/distance-magic-labeling. Twin-free counts in Table 1: 1,1,2,5,16,78,588,8047.
- Order 9 (unrefereed): github.com/zach7036/distance-antimagic-order9 (manuscript paper/study.md, "completed 8 Aug 2026", "not peer reviewed"), plus companion repo zach7036/distance-antimagic-research. The repos disclose LLM assistance. Claims:
  - all 274,668 graphs of order 9 were processed;
  - 205,914 are twin-free, and every one has an explicit labeling certificate;
  - 68,754 have twins;
  - two independent verifiers report 0 failures.
  Sanity check I did: the twin-free counts 16, 78, 588, 8047, 205914 match OEIS A004110 (1,1,1,2,5,16,78,588,8047,205914,10014882,912908876,...). So the order-9 census numbers are consistent. I did NOT rerun their certificates.

## WHAT REMAINS OPEN
- The full conjecture for every graph. Any counterexample has order >= 9 (refereed) or >= 10 (if the GitHub order-9 run is accepted).
- The tree case (KA Conjecture 3.2). It is open in general. Known for trees with l leaves and 2l vertices (Lladó–Miller, Period. Math. Hungar. 74 (2017), via Combinatorial Nullstellensatz), and for paths and subdivided stars (KA 2013).
- Disjoint unions. Open problems 1–3 of Symmetry 2021: unions of paths P_{n_i} with n_i != 3; nG for non-regular twin-free G; unions of non-regular twin-free graphs. Partially answered for some path unions by Wulandari–Simanjuntak–Saputro, EJGTA 13(2) 2025.
- Circulants. AIMS Math 2024, Conj. 3.1: C(n;{1,k}) with n even and 3<k<n/2-ish. Also Open Problem 1 there: classify all distance antimagic circulants C(n;S).

## BEST KNOWN BOUNDS / PARTIAL RESULTS (classes where the conjecture is proved)
- Paths P_n (n != 3), cycles C_n (n != 4), wheels W_n (n != 4), and subdivisions of stars: KA 2013.
- Hypercubes Q_n (n>=3), and 2G for regular distance antimagic G: Kamatchi–Vijayakumar–Ramalakshmi–Nilavarasi–Arumugam, LNCS 10398 (2017) 113–118. I could not access the full text (Springer paywall); this is per the citing papers.
- Trees with l leaves and 2l vertices: Lladó–Miller 2017.
- Unions: unions of (D,r)-regular D-antimagic graphs are closed (Symmetry 2021, Thm 2), giving unions of cycles (n_i != 4), unions of K_n, and unions of Q_n. Also P_m ∪ P_n with m,n>3, and some copies of stars and paths (Symmetry 2021). Copies nG: John–Lubis–Sugeng, J. Mat. UNAND 15(3) 2026.
- Circulants: one generator, C(n;{k}) is distance antimagic iff n != 4k. Also C(n;{1,k}) with n odd, and C(2n;{1,n}). Sources: Sy–Simanjuntak–Nadeak–Sugeng–Tulus, AIMS Math 9 (2024) 21177–21188; Patel–Vasava 2020; Shrimali–Rathod.
- Products: Cartesian, direct, strong, lexicographic, join, corona and comb products in special cases. Sources: Handa–Godinho–Singh–Arumugam, AKCE 2017 (join/corona); Cutinho–Sudha–Arumugam, AKCE 2020 (Cartesian); Shrimali–Parmar 2020; Simanjuntak–Tritama, Symmetry 14 (2022) 1411; Wulandari–Simanjuntak, EJGTA 11(1) 2023.
- Other classes: some Kneser graphs, Mycielskian, splitting and shadow graphs. Sources: Anjali–Minirani, Eng. Lett. 32 (2024), computer-aided; Yadav–Minirani, IJETT 2026.
- Vertex deletion and amalgamation preserve the property for labelings built from Roberts' completely separating systems (Wulandari–Simanjuntak–Saputro, EJGTA 2025).
- No general asymptotic or density theorem exists. Unlike the Hartsfield–Ringel edge-antimagic problem, there is no Alon et al.-style "min degree >= C log n" result. There is also no "labels from {1..cn}" injective relaxation that I could confirm. Wulandari–Simanjuntak–Saputro, "Graceful Antimagic Injection via Combinatorial Nullstellensatz", Aequationes Math. (published 2026-03-18), doi:10.1007/s00010-026-01267-9, may contain such a relaxation. Its abstract and full text were inaccessible (paywalled, abstract elided in S2/Crossref/OpenAlex). That paper should be checked by someone with access before anyone claims novelty for a Nullstellensatz-based injection result.
- Unrefereed claims in the zach7036 repo (summaries only, no proofs posted):
  - every labeling into Z_n is distance antimagic iff G = K_n or G is a perfect matching;
  - finite-field Cayley constructions.

## Counterexample claims
None found. No paper or repo claims a twin-free graph with no distance antimagic labeling. The order-9 study reports that even its 33 "hardest" order-9 graphs have >= 4.7% of all 9! labelings valid. Heuristically, valid labelings are abundant. Pair constraints with difference support 1 or 2 are automatically satisfied, and support-3 constraints fail with probability about 1/n. This makes the conjecture very plausibly TRUE. A small counterexample is unlikely, and exhaustive search is unlikely to disprove it.

## QUERIES RUN (2026-11-27)
- WebSearch (3 queries: '"distance antimagic" conjecture "distinct neighborhood" every graph'; '"distance antimagic" conjecture Kamatchi Arumugam 2024 OR 2025 arXiv'; '"distance antimagic" graphs computer verification all graphs order'). All 3 were REFUSED because the session web-search budget was exhausted (200/200). Google, Google Scholar and zbMATH were therefore NOT queried.
- arXiv API: all:"distance antimagic" (sorted by date, max 100) returned 8 hits. Also all:"distance antimagic" OR abs:"distinct neighborhoods", and all:"graceful antimagic".
- Semantic Scholar API: search "distance antimagic graphs" (100 results); paper lookups for CorpusId:31043684 (LNCS 2017), DOI 10.1007/s00010-026-01267-9, and DOI 10.3934/math.20241028. Several lookups were rate-limited (429).
- OpenAlex forward citations ("cites:") of:
  - Symmetry 2021 survey W3210154186 (15 citers);
  - LNCS 2017 W2748379990;
  - AIMS 2024 W4400205731;
  - Symmetry 2022 W4285011422;
  - EJGTA 2023 W4362733353;
  - arXiv 1312.7405 W2246775467.
  Also an OpenAlex search for "distance antimagic graphs Kamatchi".
- Crossref: query "Another Antimagic Conjecture Simanjuntak"; works/10.1007/s00010-026-01267-9.
- GitHub API: search repositories "distance antimagic". Repo contents/READMEs of fuadyasin/distance-magic-labeling, zach7036/distance-antimagic-research, zach7036/distance-antimagic-order9 and ingridlnrsmgklt/graph-labeling-dataset.
- OEIS: A004110.

## SOURCES CHECKED
- combinatorialpress.com JCMCC vol 84 paper 6 (KA 2013, scanned; I read pp.1, 6 and 7). Contains Conj 3.1, the tree Conj 3.2 and Problem 3.3. Volume is 84.
- arxiv.org/abs/1312.7405 (Simanjuntak–Wijaya). Conj 3.1 (= KA) and Conj 3.2 (D-version). Calls the problem "likely hard".
- doi:10.3390/sym13112071 (Symmetry 2021, full PDF read). Exhaustive verification for order <= 8 (Table 1, Theorem 1); Open Problems 1–3; class list.
- github.com/fuadyasin/distance-magic-labeling. Order-8 code (backtracking DAML); last push 2026-11-15. The README mentions no order-9 results.
- github.com/zach7036/distance-antimagic-order9 and distance-antimagic-research. Order-9 exhaustive claim with certificates (Aug 2026), not peer reviewed, AI-assisted, no general proof claimed. Counts match OEIS A004110.
- github.com/ingridlnrsmgklt/graph-labeling-dataset. Graph6 data with "graceful distance-antimagic" solutions. This is a different (graceful) variant and is incomplete at larger n. Not relevant to the frontier.
- aimspress math-09-08-1028.pdf (AIMS 2024 circulants, read). Calls KA "Conjecture A", still open. Adds its own Conj 3.1 and Open Problem 1.
- ejgta.org 2146 (EJGTA 2025, CSS paper, read). Still calls KA a conjecture. The list of proved classes includes Kneser graphs (Anjali–Minirani 2024). Does not mention any order-9 verification.
- arXiv 2501.05035 (Abrar–Simanjuntak 2025). Restates "computationally verified for all graphs of order up to 8 [Symmetry 2021]". Still open.
- arXiv 2505.08134 v2 (Oct 2026), 2410.19674, 2407.08211, 2501.05123, 1903.05005, 1309.7454. I grepped all of these and none makes a claim about the conjecture's status.
- OpenAlex abstracts: John–Lubis–Sugeng 2026 (copies nG); Yadav–Minirani 2026 (Mycielskian etc.). Neither claims a general result.
- Aequationes 2026 "Graceful Antimagic Injection via Combinatorial Nullstellensatz". INACCESSIBLE (Springer redirect/paywall, abstract elided). Its content is unknown.
- LNCS 10398 (2017) Kamatchi et al. INACCESSIBLE; content inferred from the citing papers (hypercubes, 2G).
- aimpl.org/graphstructureapp/1/. NOT ACCESSED: the TLS cert is expired, a curl -k fetch was denied by the permission system, and the Wayback Machine is unavailable to WebFetch. The scout's AimPL wording (Conjecture 1.45, from R. Simanjuntak) could not be verified directly.
- Not checked (search budget exhausted): Google Scholar, zbMATH Open, MathOverflow, Tao/Kalai blogs, Gallian's Dynamic Survey (DS6) current edition.

## NOTES
- Do not confuse this with the Hartsfield–Ringel antimagic conjecture (edge labels), or with local distance antimagic chromatic number papers (a different problem). "Twin-free" here means open-neighbourhood twins only, which is Sumner's "point-determining". Disconnected graphs are included in the conjecture, and one isolated vertex is allowed.
- The trivial direction (twins imply not distance antimagic) is immediate.
- Tractability:
  - Order 10 means 10,014,882 twin-free graphs. Generating them with geng plus a randomized/backtracking labeling is cheap (minutes to hours), so that gives a NEW finite frontier.
  - Order 11 means 912,908,876 twin-free graphs (A004110). That is feasible on a cluster with fast C code.
  - These counts are the twin-free classes. The total number of graphs is larger: 12,005,168 at n=10 and about 1.02e9 at n=11.
  - Given abundance heuristics, finding a counterexample is improbable, so the value of the work is only a frontier extension. A general proof would need new ideas (probabilistic or Nullstellensatz). The Lladó–Miller method handles only special trees.
- Notability: moderate. Activity is mostly in Indonesian/Indian graph-labeling groups, and the problem is listed in Gallian's survey.
