# Literature check: ulyanov-bicritical-snarks-almost-group-connected

Date of check: 2026-12-01 (lit-checker)

```
VERDICT: OPEN (confidence med-high)
CITATION(S): N. Ulyanov, "Almost-Z_2^2 and almost-Z_4 connectivities for snarks", Problem 7.1 in
  A. Onderko (ed.), Open problems of the 33rd Workshop on Cycles and Colourings, arXiv:2511.02892 (v1 only, 2025-11-04).
WHAT REMAINS OPEN: the full statement. No proof, disproof, or published computational extension found.
BEST KNOWN BOUNDS/PARTIAL RESULTS: only the poser's own checks, reported in the source:
  - verified (both groups): Petersen graph (10 v), both Blanusa snarks (18 v);
  - "converse direction" checks (property FAILS): Tietze's graph, all snarks on 24 vertices (none bicritical),
    all smallest critical non-bicritical snarks (32 v).
  No one has reported checking the bicritical snarks on 20, 22, 26, 28, ... vertices.
```

## 1. Verbatim source text (arXiv:2511.02892v1, file PROBLEMS25/Ulyanov.tex, Section 7)

Taken from the arXiv LaTeX source (downloaded 2026-12-01). Only v1 exists (4 Nov 2025).

> **7 Almost-$\mathbb{Z}_2^2$ and almost-$\mathbb{Z}_4$ connectivities for snarks** (Nikolay Ulyanov, Berlin, Germany)
>
> We borrow the terminology from F. Jaeger et al. [Jaeger]. Let $G=(V,E)$ be a directed graph, and $f$ a mapping from $E$ into a non-trivial Abelian group $A$. Associate with $f$ its *boundary* $\partial f$, a mapping from $V$ to $A$, defined by $\partial f(x) = \sum_{e \text{ leaving } x}f(e) - \sum_{e \text{ entering } x}f(e)$. We say that G is $A$-*connected* if for every $b\colon V \rightarrow A$ with $\sum_{x \in V}b(x)=0$ there is an $f\colon E \rightarrow A - \{0\}$ with $b = \partial f$ (and we call all these boundaries *admissible*).
>
> An $A$-*nowhere-zero-flow* in $G$ is such an $f$ with $\partial f = 0$. W. T. Tutte [Tutte] famously conjectured that every bridgeless graph has a $\mathbb{Z}_5$-nowhere-zero-flow. The conjecture could be reduced to considering only cubic graphs, which could be further divided into 2 classes, based on whether they are 3-edge-colourable or not.
>
> Class 2 cubic graphs are not 3-edge-colourable, and it's easy to show that they have neither a $\mathbb{Z}_4$-nowhere-zero-flow nor a $\mathbb{Z}_2^2$-nowhere-zero-flow. In the context of group connectivity, a natural question can be asked about whether other boundaries are admissible or not.
>
> The smallest class 2 cubic graph is the Petersen graph. Interestingly enough, by exhaustive search it's possible to show that for the Petersen graph all boundaries are admissible except for $\partial f = 0$, both for $\mathbb{Z}_2^2$ and $\mathbb{Z}_4$ groups. We will call such graphs *almost*-$A$-*connected* graphs.
>
> Looking at bigger examples of class 2 cubic graphs, a natural subfamily of graphs emerges known as *snarks*, which we define as cubic non-3-edge-colourable cyclically 4-edge-connected graphs with girth at least 5. Looking at the database of snarks, hosted by House of Graphs [Coolsaet], we'd like to propose the following open problem:
>
> **Problem 7.1.** Every bicritical snark is almost-$\mathbb{Z}_2^2$-connected and almost-$\mathbb{Z}_4$-connected.
>
> A snark is *bicritical* [NedelaSkoviera] if the removal of any two distinct vertices produces a 3-edge-colourable graph.
>
> As mentioned above, we have verified the proposal for the Petersen graph, and we have also verified it computationally for both Blanuša snarks on 18 vertices. Unfortunately, checking bigger snarks with exhaustive search is quite time-consuming.
>
> The proposed open problem also seems to work "in the opposite direction". We have verified that Tietze's graph, all snarks on 24 vertices (which are all non-bicritical), and all smallest critical non-bicritical snarks (a snark is *critical* if the removal of any two *adjacent* vertices produces a 3-edge-colourable graph) on 32 vertices fail to have "almost-connectivities" mentioned in the proposal.
>
> References: [Coolsaet] Coolsaet, D'hondt, Goedgebeur, House of Graphs 2.0, DAM 325 (2023) 97-107. [Jaeger] Jaeger, Linial, Payan, Tarsi, Group connectivity of graphs - a nonhomogeneous analogue of nowhere-zero flow properties, JCTB 56(2) (1992) 165-182. [NedelaSkoviera] Nedela, Skoviera, Decompositions and reductions of snarks, JGT 22(3) (1996) 253-279. [Tutte] Tutte, A contribution to the theory of chromatic polynomials, Canad. J. Math. 6 (1954) 80-91.

### Exact definitions used in the source
- snark: cubic, not 3-edge-colourable, cyclically 4-edge-connected, girth >= 5.
- boundary: $\partial f(x)$ = (sum over edges leaving x) minus (sum over edges entering x), for a fixed orientation of G.
- admissible: a zero-sum $b: V\to A$ equal to $\partial f$ for some $f: E\to A\setminus\{0\}$.
- almost-A-connected: every zero-sum boundary except $b \equiv 0$ is admissible (and $b=0$ is not, i.e., the "except" is exact).
- bicritical (Nedela-Skoviera): G - u - v is 3-edge-colourable for every pair of distinct vertices u, v.
- critical: same but only for adjacent u, v.

### Discrepancies with statement.md
1. No substantive discrepancy in the mathematics. statement.md's open question about the definition of "snark" is answered: the source requires **cyclically 4-edge-connected and girth >= 5**. (Bicritical snarks in the usual broader sense are automatically cyclically 4-edge-connected with girth >= 5 by Nedela-Skoviera, so this is harmless.)
2. The source labels it "Problem 7.1" but phrases it as an assertion ("Every bicritical snark is ..."); it is effectively a conjecture. The poser explicitly says it was suggested by data, not proved.
3. The source also reports the "converse" observations (Tietze, all 24-vertex snarks, the 32-vertex critical non-bicritical snarks fail the property). This suggests the poser expects almost-connectivity possibly to characterize bicriticality; that converse is NOT part of Problem 7.1. Note Tietze's graph is not a snark under this definition (it has triangles), and it is not bicritical.
4. statement.md's "Verified by the poser for Petersen and both Blanusa snarks" matches the source.
5. "Both" in the Problem: each bicritical snark must have both properties (for Z_2^2 and for Z_4).

## 2. Query log (all 2026-12-01)

| # | Engine | Query | Result |
|---|---|---|---|
| 1 | arXiv e-print | download source of 2511.02892 | got Ulyanov.tex (verbatim above) |
| 2 | arXiv abs page | 2511.02892 versions | v1 only, 2025-11-04, no comments |
| 3 | WebSearch (extended) | `Ulyanov "Graph Puzzles" zenodo` | Zenodo IV.2-preview, arXiv I.1, II.1; alphaXiv/Scholar profiles |
| 4 | WebSearch (extended) | `"almost-Z4-connected" OR "almost group connected" OR "almost-A-connected" snark bicritical` | only the source |
| 5 | Zenodo API | `creators.name:Ulyanov`, `Ulyanov snark`, `"Graph Puzzles"`, `snark connected boundary` | 4 Graph Puzzles records (below); nothing on boundaries |
| 6 | Zenodo API | `creators.orcid:0009-0007-3702-7177` (Ulyanov's ORCID, from Zenodo metadata) | exactly 4 records: III.2, III.3, IV.1, IV.2 previews |
| 7 | Zenodo API | `"Nikolay Ulyanov"`, `Ulyanov Nikolay`, `bicritical snark` | no further relevant records |
| 8 | arXiv API | `au:Ulyanov_N`; `au:Ulyanov AND cat:math.CO` | 2501.05348, 2603.23328, 2607.13225, 2608.10028, 2511.02892 |
| 9 | arXiv API | `ti:"Graph Puzzles"` | I.1, II.1, III.1 only |
| 10 | arXiv API | `all:bicritical AND all:snark` | 2406.16618, 1709.08111 (not relevant to boundaries) |
| 11 | arXiv API | `abs:"group connectivity" AND abs:snark` | none |
| 12 | arXiv API | `abs:"group connectivity" AND abs:cubic`; `all:snark AND all:connected AND all:boundary` | 2009.06867 only; nothing relevant |
| 13 | WebSearch (extended) | `Ulyanov snark "Z_4-connected" OR "Z4-connected" OR "Z_2^2-connected" boundary admissible Petersen graph` | only the source |
| 14 | WebSearch (extended) | `Petersen graph group connectivity "nowhere-zero" prescribed boundary Z_2 x Z_2 cubic class 2 all nonzero boundaries` | nothing on prescribed boundaries for snarks |
| 15 | WebSearch | `2511.02892 Cycles and Colourings open problems cited OR solved Ulyanov almost connectivity` | no follow-up |
| 16 | Semantic Scholar API | citations of arXiv:2511.02892 | empty list |
| 17 | OpenAlex API | works citing W7104267185 (=2511.02892) | 4 citing works, none about Problem 7.1 |
| 18 | Google Scholar | `"almost-Z4-connected" OR ...` | NOT ACCESSIBLE (redirect/captcha) |
| 19 | Google Scholar profile HUyWBJYAAAAJ (via WebFetch) | publication list | no follow-up item on the problem |
| 20 | alphaXiv profile @nikolay-ulyanov | publication list | same 8 items; nothing new |
| 21 | WebSearch | `Husek Mohelnikova Samal "Group connectivity: Z_4 vs Z_2^2"` | background (1711.03895, 2009.06867) |
| 22 | WebSearch (extended) | `snark "group connectivity" boundary nowhere-zero Z_2^2 ... 2026` | nothing on snark boundaries |
| 23 | WebSearch | `mathoverflow snark nowhere-zero Z4 "prescribed boundary" OR "group connected" Petersen graph boundary` | no MO thread |
| 24 | WebSearch | `"Open problems of the 34th Workshop on Cycles and Colourings"` | not found (no 2026 list yet) |
| 25 | WebSearch | `github snark "almost" Z4 connected boundary bicritical Ulyanov conjecture verification` | nothing |
| 26 | WebSearch (extended) | `"bicritical snarks" nowhere-zero flow boundary "two vertices" Z_2 x Z_2 colouring arXiv 2026` | 1709.08111, 2604.22501 (background only) |
| 27 | zbMATH Open API | `almost connected snark`, `bicritical snark`, `group connectivity snark` | bicritical-snark classics only; nothing on the problem |
| 28 | WebSearch | AI-claims query (`AI solves snark conjecture "almost" "Z_4" connected bicritical ... AlphaEvolve OR GPT OR Claude 2026`) | no AI claim about this problem |
| 29 | GitHub API | repos of user gexahedron (Ulyanov's GitHub, linked from his arXiv sources) | 24 repos; cloned and grepped 6 relevant ones |
| 30 | grep | arXiv sources of 2501.05348, 2603.23328, 2607.13225, 2608.10028 for almost-/group connectivity/admissible/bicritical/2511.02892 | no mention of Problem 7.1 or group connectivity |
| 31 | grep (crude zlib text extraction) | 4 Zenodo PDFs | no mention of group connectivity / almost-connectivity |

## 3. Sources checked

- arXiv:2511.02892v1 (source tarball): verbatim text above. Only version.
- Zenodo 23189149, Graph Puzzles III.2-preview: Strong five-cycle double covers (2026-10-06): 5-CDC through circuits C with G - V(C) colourable; uses F_2^2-flows but no group connectivity / boundaries. Not relevant.
- Zenodo 23261441, Graph Puzzles IV.1-preview: Factorisations of hypohamiltonian and permutation snarks (2026-10-09): unique factorisation along 4-edge-cuts, uses the factorisation theorem for bicritical snarks. No boundaries. Not relevant.
- Zenodo 23261533, Graph Puzzles IV.2-preview: Four perfect matchings for snarks with a two-circuit 2-factor (2026-10-09): perfect matching index. Not relevant.
- Zenodo 23261578, Graph Puzzles III.3-preview: Oriented 5-CDC of snarks with colouring defect three (2026-10-09). Not relevant.
- Zenodo 23196817 (Cyclically 4-edge-connected cubic graphs of unbounded Petersen defect) appeared in search; not by Ulyanov's ORCID; Petersen colouring topic. Not relevant.
- arXiv:2501.05348 (Graph Puzzles I.1, Oriented Berge-Fulkerson; v3 2026): no mention of group connectivity.
- arXiv:2603.23328 (Graph Puzzles II.1, counterexamples to Jain's second unit-vector-flow conjecture): no mention.
- arXiv:2607.13225 (Graph Puzzles III.1, Sabidussi's compatibility conjecture with 4 colours; Chevalley-Warning over F_2^2): no mention of Problem 7.1. (Method note: Chevalley-Warning/bilinear balancing over F_2^2 could be a tool for Z_2^2 boundaries.)
- arXiv:2608.10028 (Goedgebeur, Jooken, Macajova, Mattiolo, Mazzuoccolo, Ulyanov; Petersen colouring conjecture disproved): no mention.
- Ulyanov's research page (github.com/gexahedron/gexahedron.github.io, research/index.html, updated 2026-10-18): lists the C&C 2025 entry with no update/solution; Graph Puzzles II.2-preview (S^2-flows) is a working draft, not on Zenodo.
- GitHub gexahedron repos snark-book, graph-book, cycle-double-covers, unit-vector-flows, graph-puzzles-lean: only hits are old notes "group connectivity?" and Jaeger's Z4 vs Z2xZ2 conjecture; no code or results on almost-connectivity. ("bicritical" hits in graph-puzzles-lean are about factorisation / matching theory, not boundaries.)
- OpenAlex citing works of 2511.02892: 2607.23462 (strong chromatic index), 2610.41950 (strong edge-colourings of truncations), 2610.41820 (Alon-Tarsi of 4-regular circulants), 2611.16649 (2-homogeneous colourings). None concern Problem 7.1.
- Semantic Scholar: no citations indexed.
- Google Scholar search: NOT ACCESSIBLE (redirect). Profile page accessed.
- arXiv:1711.03895 Husek-Mohelnikova-Samal, Group connectivity: Z_4 v. Z_2^2 (JGT 93 (2020) 317-327): background; Z_4- and Z_2^2-connectivity are independent; computer-aided.
- arXiv:2009.06867 Han-Li-Li-Wang, Group connectivity under 3-edge-connectivity: background.
- arXiv:1709.08111 Macajova-Skoviera, Critical and flow-critical snarks coincide: background; relates criticality to nowhere-zero 4-flows after contracting/identifying, which is close to admissibility of boundaries supported on two vertices (see NOTES).
- arXiv:2604.22501 (flow resistance, Z_2^2): background only.
- zbMATH: Steffen "On bicritical snarks" (Math. Slovaca 2001), "Non-bicritical critical snarks" (1999), "Cyclically 5-edge connected non-bicritical critical snarks" (1999), Mazak-Rajnik-Skoviera 2026: background on bicritical snarks; none about boundaries.
- arXiv:1206.6690 Brinkmann-Goedgebeur-Hagglund-Markstrom, Generation and properties of snarks: abstract checked; it is the source of snark lists up to 36 vertices; I did not verify the per-order counts of critical/bicritical snarks from its tables.

## 4. Known partial results (who checked what)

| Graph(s) | Bicritical? | Almost-Z_2^2 & almost-Z_4? | Checked by |
|---|---|---|---|
| Petersen (10 v) | yes | yes (both) | Ulyanov, exhaustive search (in source) |
| Blanusa snarks, both (18 v) | yes | yes (both) | Ulyanov, computational (in source) |
| Tietze's graph (12 v, not a snark: has triangle) | no | fails | Ulyanov (in source) |
| all snarks on 24 v (all non-bicritical) | no | fail | Ulyanov (in source) |
| smallest critical non-bicritical snarks (32 v) | no | fail | Ulyanov (in source) |
| bicritical snarks on 20, 22, 26, 28, ... v | yes | **unchecked** | nobody found |

No proof for any infinite family, no counterexample, no further computations found anywhere (arXiv, Zenodo, GitHub, blog, Scholar profile, OpenAlex/S2 citations, zbMATH).

## 5. Notes affecting tractability

- The source does not say whether "fail" in the converse direction means failure for Z_2^2, for Z_4, or both.
- Necessary-condition link with bicriticality (my observation, not in the source): for Z_2^2, a boundary supported on two vertices {u,v} with b(u)=b(v)=c != 0 is admissible iff the graph obtained by identifying u and v (or an equivalent local modification) has a nowhere-zero Z_2^2-flow; Macajova-Skoviera 1709.08111 connect (bi)criticality with such flow conditions. So the 2-point-supported boundaries are presumably exactly where bicriticality enters; boundaries with larger support are the real content. Check this carefully before relying on it.
- At a cubic vertex with b(v) = c != 0 in Z_2^2, the admissible local triples are {c,c,c} or {a,a,c} (a != 0); with b(v)=0 the three values are the three distinct nonzero elements. So for Z_2^2 the problem is a "colouring with defect vertices" question, amenable to SAT/exact search; the number of zero-sum boundaries is 4^{n-1} (Z_2^2) resp. 4^{n-1} (Z_4), so naive exhaustive search over boundaries is the bottleneck the poser mentions (4^{19} ~ 2.7e11 for n=20), but symmetry (automorphisms) and local reductions should cut this.
- Per-order counts of bicritical snarks (from memory, NOT verified here): 10:1, 18:2, 20:1, 22:2, 24:0, 26: ~100, ... A counterexample search on the 20- and 22-vertex bicritical snarks is the cheapest next step.
- No AI-assisted claims about this problem found.

## 6.2 novelty re-check (2026-12-01)

Mode: method/lemma search (not the problem name). Problem-name search was not repeated (see sections 1-5).

### Queries run (all 2026-12-01)

| # | Engine | Query / action | Finding |
|---|---|---|---|
| N1 | WebSearch (extended) | `Catlin collapsible graph "every even subset" spanning connected subgraph odd vertices group connectivity Z_2 x Z_2` | Catlin's definition confirmed: G collapsible iff for every even R there is a spanning connected H with O(H)=R (arXiv 2109.05660, 1601.01365) |
| N2 | WebSearch (extended) | `"collapsible" "group connectivity" Lai survey Z_4-connected implies collapsible ...` | Lai: collapsible implies Z4- and Z2^2-connected; LLSZ 2011 survey conjecture for all \|A\|>=4 |
| N3 | arXiv e-print | source of 2009.06867 (Han-Li-Li-Wang), grep "collapsible" | verbatim, Sec. "Concluding remarks": "A graph G is collapsible if for any N of even order, there is a spanning connected subgraph of G whose vertices have degree exactly odd in N and even otherwise. Lai [LaiH99] showed that every collapsible graph is both Z4-connected and Z2^2-connected." [LaiH99] = H.-J. Lai, Extending a partial nowhere-zero 4-flow, JGT 30 (1999) 277-288 |
| N4 | WebSearch | `Lai "Extending a partial nowhere-zero 4-flow" ...` | paper not accessible |
| N5 | zbMATH API | ti:"Extending a partial nowhere-zero" | Zbl 0920.05023; review mentions only the extension theorem (2 edge-disjoint spanning trees, cuts of size <= 4), not the collapsible lemma |
| N6 | curl | WVU Lai PDF directory | timed out; Lai 1999 full text NOT ACCESSED |
| N7 | WebSearch | `"Group connectivity and group colorings of graphs" survey ... collapsible` | survey (Acta Math Sinica 27 (2011) 405-434) not accessible in full text |
| N8 | arXiv e-print | source of 1711.03895 (Husek-Mohelnikova-Samal), read Sec. 1-3 | computer search; forbidden-assignment / flow-equivalence algorithm; explicitly "not interested in snarks"; no T-join/parity criterion, no t+2beta decomposition, nothing on \|T\|<=2 |
| N9 | WebSearch (extended) | characterization `"Z_2^2-connected"` spanning subgraph odd vertex set parity components criterion | none beyond collapsibility (sufficient only) |
| N10 | WebSearch (extended) | bicritical snark identifying two vertices nowhere-zero 4-flow G/{u,v} Macajova Skoviera | MS DMGT 41 (2021) 503-511 = arXiv 1709.08111: 4-vertex-critical iff bicritical; nothing in boundary language |
| N11 | WebFetch | houseofgraphs.org/meta-directory/snarks | JS page, content NOT readable via fetch |
| N12 | arXiv e-print | source of 1206.6690 (BGHM, Generation and properties of snarks) grep critical | no critical/bicritical counts in this paper |
| N13 | arXiv e-print | source of 1709.08111 | no count tables |
| N14 | arXiv e-print | source of 2112.04335 (Goedgebeur-Macajova-Skoviera, Morphology of small snarks), Table "Numbers of critical snarks by connectivity" and Table "Classification of all cyclically 5-connected bicritical snarks" | see HoG section below |
| N15 | local | `wc -l` on compute/data_hog lists | 4_edge_critical: 1,2,1,2,111,33,115,29 (n=10..32); 4_vertex_critical: 1,2,1,2,111,33,115,13,40328,13720 (n=10..36) |
| N16 | WebSearch | Kochol "Polynomials associated with nowhere-zero flows" ... prescribed boundary | led to Kochol EJC 29(1) (2022) P1.19 |
| N17 | WebFetch | combinatorics.org v29i1p19 abstract | Kochol: the number of nowhere-zero A-chains with boundary b equals a polynomial F(G,alpha;\|A\|) depending only on \|A\| and the zero-sum pattern alpha of b on connected vertex sets |
| N18 | WebSearch (extended) | `"Eulerian-connected" graph spanning (u,v)-trail Petersen graph 3-edge-connected cubic snark` | supereulerian/Petersen-reduction literature (Catlin); nothing on snarks being "trail-connected" |
| N19 | WebSearch | `"Eulerian-connected" "spanning (u,v)-trail" definition Lai collapsible` | Eulerian-connected := spanning (u,v)-trail for all u,v INCLUDING u=v (Luo-Chen-Chen 2006); collapsible => Eulerian-connected |
| N20 | WebSearch | `Lai 1999 collapsible Z_2 x Z_2 connected proof spanning connected subgraph O(H) ...` | only citations of Lai's lemma, proof not reproduced in any accessible source |
| N21 | WebSearch | hypohamiltonian snarks bicritical / Hamiltonian path between any two vertices | Steffen (Math. Slovaca 51 (2001)): hypohamiltonian snarks are bicritical; Goedgebeur-Zamfirescu "good pairs" (Hamiltonian v-w paths) |
| N22 | WebSearch | cubic class-2 new vertex adjacent to three vertices / Kempe chain bicritical boundary three vertices | nothing relevant |

Not accessed: Lai 1999 JGT full text; LLSZ 2011 survey full text; House of Graphs meta-directory page text (JS-rendered); Google Scholar (captcha, as before).

### House of Graphs bicritical lists: what they are (resolves the non-monotonicity)

Source: Goedgebeur-Macajova-Skoviera, "Morphology of small snarks", arXiv:2112.04335, Table "Numbers of critical snarks by connectivity" (lambda_c = cyclic connectivity), read in the arXiv LaTeX:

| n | 10 | 18 | 20 | 22 | 24 | 26 | 28 | 30 | 32 | 34 | 36 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| critical (total) | 1 | 2 | 1 | 2 | 0 | 111 | 33 | 115 | 29 | 40,330 | 14,548 |
| of which lambda_c=5 | 1 | 0 | 1 | 2 | 0 | 8 | 1 | 11 | 13 | 1,503 | 568 |

Text: "there are exactly 55172 critical snarks of order not exceeding 36, but only 846 of them are strictly critical" (cites HoG [BCGM] and MS:crit). Table sums to 55,172.
Our local HoG files: `4_edge_critical_snarks.n` = critical (1,2,1,2,111,33,115,29 for n<=32, matching the table); `4_vertex_critical_snarks.n` = bicritical (1,2,1,2,111,33,115,13,40328,13720). Strictly critical = 0 for n<=30, 16 (n=32), 2 (n=34), 828 (n=36); total 846, exactly matching the paper. (Consistent with Ulyanov's "smallest critical non-bicritical snarks on 32 vertices".) The paper also says that all 13 bicritical 32-vertex snarks are cyclically 5-connected (Table "Classification...": 13 at n=32).
Conclusion: the lists are the complete sets of critical/bicritical snarks (girth >= 5, cyclically 4-edge-connected, the standard BGHM snark universe) for each order <= 36, obtained by filtering the complete BGHM snark lists. The non-monotone pattern (26:111, 28:33, 30:115, 32:13, 34:40,328, 36:13,720) is GENUINE and appears in the published table; it is not a list restriction. (The cause, roughly: most critical snarks have lambda_c=4 and arise as dot products, which are concentrated on orders = 2 mod 4 in this range; the paper does not state a parity explanation, so treat this as unexplained-but-confirmed.) Completeness still rests on BGHM's generation (independently confirmed by HoG and by the Morphology authors' use of it) -- no second independent generation exists that I found. claims.md §1.4 can replace "HoG's claim, not re-derived / should confirm" with "counts agree with Goedgebeur-Macajova-Skoviera arXiv:2112.04335 Table (critical snarks by connectivity) and its count of 846 strictly critical snarks".

### Per-item verdicts (claims.md)

- **L0.2 / L0.3** (vertex rule, parity vectors): KNOWN, folklore (Tutte 1954; parity lemma).
- **L0.4** (JLPT-type count depends only on \|A\| and zero pattern): KNOWN -- M. Kochol, "Polynomials counting nowhere-zero chains in graphs", Electron. J. Combin. 29(1) (2022) P1.19 (main theorem, abstract checked). The Fourier proof is standard. Cite Kochol rather than (or in addition to) JLPT.
- **L0.5** (Tutte Z4 vs Z2^2 flows): KNOWN (Tutte 1954); boundary version = Kochol 2022.
- **L0.6** (T-joins in a forest): KNOWN, textbook.
- **L0.7** (Z2^2-flow -> Z4-flow with parity control, g = chi_D + 2 chi_C): KNOWN construction (Jaeger 1979 / standard proof that a nz 4-flow exists iff two even subgraphs cover E; e.g. C.-Q. Zhang, Integer Flows and Cycle Covers). The parity-control statement is an immediate restatement. EASY COROLLARY.
- **L0.8** (exact criterion (★) via b = t + 2beta, H with odd(H)=T, component parity): the METHOD (odd part = spanning subgraph with prescribed odd set, even part = T-join inside it) is the mechanism of Lai 1999's "collapsible => Z4- and Z2^2-connected" (statement verified via Han-Li-Li-Wang arXiv:2009.06867; Lai's proof text NOT accessed, so I cannot confirm he states the iff with the Z4 correction term \|T cap K\|/2). The exact iff with the component condition (★), in particular the Z4 term, was not found anywhere. Verdict: NEW as stated, but routine; must cite Lai 1999 as the source of the method.
- **L0.9** (good T => every b with T(b)=T admissible, both groups): EASY COROLLARY / KNOWN in substance -- it is the per-T content of Lai 1999 (collapsible => A-connected for \|A\|=4).
- **L0.10**: EASY COROLLARY (Kochol 2022 / L0.5).
- **Cor 1.5 / Thm 5.1** ((C1) => almost-A-connected for both groups): EASY COROLLARY of Lai 1999's argument. (C1) is exactly Catlin's collapsibility (Catlin 1988, JGT 12) with the case R = empty removed. For a cubic graph R = empty asks for a Hamiltonian cycle, so a class-2 cubic graph is never collapsible and (C1) is the strongest possible "punctured collapsibility". The restriction of (C1) to \|T\|=2 is "a spanning (u,v)-trail exists for all u != v", i.e. Eulerian-connectedness (Luo-Chen-Chen 2006) minus the u=v case. Neither the punctured notion nor its application to snarks was found in the literature. Name it as such in claims.md and cite Catlin 1988, Lai 1999, Han-Li-Li-Wang 2009.06867 (which restates both).
- **Item 1** (computational theorem, n <= 32 plus samples): NEW. No prior computation beyond Ulyanov's (Petersen, Blanusa) found. HoG list completeness: see section above (counts now confirmed against a published table).
- **Thm 2.1** (two-point lemma): KNOWN in substance -- Macajova-Skoviera, Critical and flow-critical snarks coincide, DMGT 41 (2021) 503-511 (arXiv:1709.08111), Thm 4 (G-u-v colourable iff G/{u,v} has a nz 4-flow); the Z2^2 direction is folklore (colourings of G-u-v extended by the missing colours). The boundary formulation and value-independence (all three values, the Z4 a=2 case) are NEW but routine. No source states it in boundary language.
- **Cor 2.2** (almost-A-connected => bicritical; converse of 7.1): EASY COROLLARY of MS Thm 4 (+ MS: 4-vertex-critical iff bicritical). Not stated anywhere I found; Ulyanov's source only reports computational "opposite direction" observations. Record as "easy corollary of [MS21, Thm 4]", not as a new theorem.
- **Remark 2.3** (bicritical class-2 cubic => girth >= 5, cyclically 4-edge-connected): KNOWN -- Nedela-Skoviera, JGT 22 (1996), Prop. 4.1 (also restated in arXiv:2112.04335 and 1709.08111).
- **Thm 3.1** (3-supports <-> nz flow on G+w; value and group independence): NEW (not found), routine.
- **Thm 3.2 / 3.3 / Cor 3.4** (Kempe criterion; distance <= 2): NEW in this application (Kempe switching itself is classical). Not found.
- **Thm 3.5, Lemma 3.6**: NEW (not found), elementary.
- **Thm 4.3** (Z4 and Z2^2 agree when \|T\| <= 2): EASY COROLLARY of Kochol 2022 (equal zero patterns => equal counts); the observation that the shifted b2 has the same zero pattern was not found anywhere. HMS (1711.03895) and Han-Li-Li-Wang (2009.06867) show Z4- and Z2^2-connectivity are inequivalent in general; no contradiction (they concern full connectivity, not \|T\| <= 2). Record as "new observation, immediate from Kochol".
- **Lemma 4.5 / Thm 4.6** (shift lemma; equal counts when every bad T has a shift set): NEW (not found). Related open question: Han-Li-Li-Wang Problem (max k such that 3-edge-connected graphs with <= k 3-edge-cuts have Z4 <=> Z2^2 connectivity; 9 <= k <= 47) -- different setting, worth a pointer.
- **Prop 5.2** ((C2) <=> 2*1_S admissible; redundancy): NEW, trivial corollary of (★).
- **Thm 5.3** ((ND) => almost-Z2^2; Kempe lemmas E1-E5): NEW (not found); E1/E2 are standard Kempe facts.
- **Item 6** (certificates: KC false in general; GKC0 all-pairs fails in bicritical snarks): NEW computational.
- **Item 7**: open; nothing in the literature resolves (C1) for bicritical snarks. Note the Hamiltonian flavour: Steffen (Math. Slovaca 51 (2001)) proved hypohamiltonian snarks are bicritical; (C1) at \|T\|=2 asks for spanning u-v trails, a Hamiltonian-path-type property (cf. Goedgebeur-Zamfirescu "good pairs"). No result on spanning trails in snarks was found.

### Overall
No literature result makes Problem 7.1 or any of the intended main items KNOWN beyond what claims.md already credits. Two citations must be ADDED: Kochol 2022 (for L0.4 / Thm 4.3) and Lai 1999 + Catlin 1988 (for the method of L0.8-L0.9 and the identification (C1) = collapsibility without R = empty). Problem status unchanged: OPEN.
