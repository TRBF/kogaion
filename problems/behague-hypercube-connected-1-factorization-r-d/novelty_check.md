# Novelty re-check: r(d) = 3 for 3 <= d <= 54 via lifted (ker L-invariant) 1-factorizations + covering lemma

Date: 2026-11-27. Mode: Section 6.2 novelty re-check (literature checker).

```
VERDICT: PARTLY KNOWN.
- KNOWN (published or immediate): r(d) >= 3 for all d >= 3 (Laufer 1980, via Behague 2019 Thm 1). r(3) = r(4) = 3 (immediate from Behague's K_{2,2}). r(6) = 3 (immediate corollary of Lambard arXiv:2607.15609, never stated by him).
  The covering lemma is a standard fact: components of a derived/regular-cover graph are in bijection with the cosets of the local voltage group (Gross-Tucker). It must be attributed, not claimed.
  "Lifting an edge colouring/1-factorization from a quotient Cayley graph" is a folklore technique, the 1-factor analogue of the Factor Group Lemma for Hamilton cycles in Cayley graphs.
- NEW (no trace found anywhere): any statement that r(d) = 3 for any d in {5, 7, 8, ..., 54}. Published upper bounds for these d are only ceil(d/2)+1 (Behague) and 45 log2 d for d >= 3000 (Hollom-Randall Shaw).
  Also new: applying translation-invariant (ker L-invariant) 1-factorizations of Q_d, i.e. lifts from coset graphs Cay(F_2^m, {L(e_i)}), to Behague's question. No paper on hypercube 1-factorizations (Behague, Gochev-Gotchev, Lambard, Hollom-Randall Shaw) uses quotients or voltage arguments.
```

## (1) Is the lifting/voltage construction already in the hypercube 1-factorization literature?
- **Lambard, arXiv:2607.15609 (Jul 2026).** I read the full text (pdftotext). His Q_6 certificate was found in two stages: Boolean constraint (SAT) search on proper 6-edge-colourings with "orbit normalization", a "factorization-sign condition" and lazy connectivity cuts, then a seeded beam search over Kempe-component trades. There is **no quotient, lift, or translation-invariance**. He addresses only G[F] = K_{3,3} and never mentions r(d) or Behague's Question 5.
- **Behague, arXiv:1811.06389 / Discrete Math 342 (2019).** I read Section 2. The construction views Q_{k+l} as the product Q_k x Q_l. Matchings on the copies Q_k^v come from Stong's directed Hamilton decomposition (Corollary 4: A_i, B_i with A_i u B_i Hamiltonian). The choice depends on v = empty set versus not, or on the parity of u ("direction respecting" factorizations, Section 3). This is a product/"blow-up" construction. It is **not** translation-invariant under a subgroup in the claimed sense and uses no voltage argument. Hamiltonicity is proved by tracing the cycle directly.
- **Gochev-Gotchev (Graph Theory Notes NY 58, 2010), k-semi-perfect.** I did not access the full text (only ResearchGate/secondary descriptions via Behague and Hollom-Randall Shaw). Behague describes her Proposition 5 as "a generalisation of Gochev and Gotchev's construction", so it is the same product type. I found no indication of quotient constructions.
- **Hollom & Randall Shaw, arXiv:2508.15698.** I read the full text (grepped). They start from the directional matchings and apply random local "square swaps" at most points of a Hamming code C, plus larger 6-cube swaps. The Hamming code is used only as a well-spread set of perturbation sites. The result is **not** C-invariant, and there is no lift or voltage argument. They give r <= 45 log2 d for d >= 3000. Note: of all the prior work, this is the closest relative of the ker L idea (linear codes in Q_d), but it is used differently.
- **Voltage-graph / Cayley literature.** The general technique exists: Cayley graphs are lifts, and Hamilton cycles are lifted from quotients via the Factor Group Lemma (Witte-Gallian survey, used throughout Morris et al. on Cayley graphs of order 16p, 8pq, etc.). The quotient of Q_d by a binary linear code is the standard "coset graph" (Brouwer-Cohen-Neumaier). Abdollahi, arXiv:0705.0193, shows 1-factorizability of Cayley graphs, but not connectivity of unions. I found **no** paper that lifts 1-factorizations of a coset graph of F_2^d to Q_d in order to control connectivity of unions of factors, and no hypercube paper that uses voltages for this.
- **Forward citations (2026-11-27).**
  - OpenAlex cites:W2900556060 (Behague 2019): exactly 4 citers. These are the Leader-60 collection, Hollom-Randall Shaw, Lambard, and arXiv:2601.11418 (quantum walks, irrelevant).
  - Semantic Scholar citations of 1811.06389: the same plus a Gregor lecture note (2020, "The number of perfect matchings", irrelevant).
  - Semantic Scholar citations of 2508.15698 and of 2607.15609: **none**.
  - So nothing has appeared since Lambard that computes r(d) for any d.

## (2) Is r(d) <= 3 for d <= 54 implicit in a known result?
- Behague's K_{k,l} factorizations give r <= ceil(d/2)+1. For d >= 5 they do not give 3: two factors on the same side together with a third from the same side may be disconnected, and for d >= 5 some side has at least 3 vertices. So r(d) <= 3 follows from G[F] alone only for d <= 4, or for d = 6 using K_{3,3}.
- Semi-perfect 1-factorizations (Craft; Gochev-Gotchev; Kralovic-Kralovic; Chitra-Muthusamy): G[F] contains a star. This does not give 3-connectivity of all triples.
- I found no family of hypercube 1-factorizations in the literature (Latin squares, Steiner systems, "connected 1-factorizations") with all triples connected. The term "connected 1-factorisation" in recent literature (e.g. Electron. J. Combin. 31(4) P62, "An Infinite Family of Connected 1-Factorisations of Complete 3-uniform hypergraphs") refers to complete (hyper)graphs, not Q_d.
- Hollom-Randall Shaw explicitly say a constant upper bound is "entirely plausible" but unknown, and they treat even the small d as unresolved beyond Behague's bound. **So no, it is not implicit.**

## (3) Covering lemma: standard, attribute it
The claim is: the union of colour classes S in Q_d is connected iff the base S-union is connected and its cycle voltages span ker L. This is the standard connectivity criterion for derived graphs of (permutation/regular) voltage graphs: the number of components of the derived graph equals the index of the local voltage group (the subgroup generated by the net voltages of closed walks at a base vertex, equivalently of the fundamental cycles with respect to a spanning tree) in the voltage group. Here the voltage group is ker L (or, depending on the setup, the deck group C = ker L acting by translation), and the derived graph of the S-subgraph is exactly the S-union in Q_d. References:
- J. L. Gross and T. W. Tucker, *Topological Graph Theory*, Wiley 1987 (Dover 2001), Section 2.5 ("the local group" / components of derived graphs). The exact theorem number was not verified (I did not access the book); cite it as "Gross-Tucker 1987, Sec. 2.5" or check the number in a copy.
- J. L. Gross, "Voltage graphs", Discrete Math. 9 (1974) 239-246 (origin of voltage graphs).
- Equivalently, covering-space theory: Hatcher, *Algebraic Topology*, Sec. 1.3 (components of a cover correspond to orbits of the pi_1 image / the monodromy).
- Also summarised in Wikipedia "Voltage graph" and in recent generalisations (e.g. "Generalised voltage graphs", European J. Combin. 2021; arXiv:2602.20996 "Voltage quantum graphs and a Gross-Tucker theorem").

The verifier's report (verification.md) already treats the lemma as correct. It should be presented as "a standard fact (Gross-Tucker), included for completeness", not as a new lemma. Also standard: an edge colouring of the base lifts to a proper edge colouring of the cover. With per-label indexing, tau(y,i) = tau(y + a_i, i) is exactly the condition that the colouring is well defined on the base multigraph.

## What is genuinely new (assuming the certificates verify, which verification.md reports they do)
1. r(d) = 3 for d = 5, 7, 8, ..., 54. Of these, d = 5 and 7-10 were already found in this project's lit-check by Kempe annealing. The d >= 11 values are new only via the lift method. None of these values appears anywhere.
2. The reduction: one small Cayley base, Cay(F_2^m, {a_i}) with 2^m <= 256 vertices and a "3-connected, voltage-spanning" edge colouring, certifies a whole Q_d. This is a compact certificate (size 2^m * d instead of 2^d * d), so the d <= 54 range is checkable. The method is standard covering theory, but its application here is new as far as I can find.
3. Not new: the lower bound r(d) >= 3, the covering lemma itself, or r(3), r(4), r(6).

Novelty assessment: a modest but genuine new partial result. It is finite-range computational evidence plus a reusable certificate scheme. It does not settle the open asymptotic question of whether r(d) is bounded. If a single base or family yields all d (e.g. a uniform base family with m growing slowly), that would be a substantial new result. Nothing in the literature does that.

## QUERIES RUN (all 2026-11-27)
1. curl arXiv PDF 2607.15609, 1811.06389, 2508.15698, then pdftotext. Read Lambard in full, Behague Section 2, and grepped all three for quotient|cover|lift|voltage|translation|invariant|kernel|Cayley|symmetr.
2. WebSearch: "1-factorization hypercube lift Cayley graph quotient voltage connected union of perfect matchings"
3. WebSearch: "\"perfect 1-factorization\" hypercube Q_n covering graph quotient construction"
4. WebSearch: "Behague r(d) \"1-factorization\" hypercube union of three 1-factors connected"
5. WebFetch arxiv.org/html/2609.09225 (Potapov survey). It covers Latin squares and 1-factorizations generally; the excerpt has nothing on r(d) or hypercube lifts. The full Section 16 was not visible in the fetch.
6. WebSearch: "hypercube 1-factorization \"any three\" perfect matchings union connected"
7. WebSearch: "Gochev Gotchev k-semi-perfect 1-factorizations Q_n Craft's conjecture construction"
8. WebSearch: "Gross Tucker voltage graph derived graph number of components index of local group theorem"
9. WebSearch: "translation-invariant 1-factorization hypercube \"Hamilton\" perfect matchings linear map kernel construction Q_n"
10. WebSearch: "arXiv 2026 hypercube 1-factorization every three 1-factors connected r(d)=3"
11. Semantic Scholar API citations: arXiv:2508.15698 (0), arXiv:2607.15609 (0), arXiv:1811.06389 (5, listed above). The first call to 1811.06389 returned 429; a retry succeeded.
12. OpenAlex cites:W2900556060 (4 citers, listed above).
13. GitHub API repo search "hypercube 1-factorization" and "behague hypercube": 0 results.
14. arXiv API search abs:hypercube AND abs:factorization, newest 30: only Lambard is relevant (no newer paper through 2026-11-18).
15. curl arXiv API id_list 0705.0193 (Abdollahi, 1-factorizations of Cayley graphs): 1-factorizability only.
16. WebSearch: "\"Factor Group Lemma\" Hamiltonian cycle Cayley graph voltage generates normal subgroup Witte Gallian"
17. WebSearch: "1-factorization hypercube \"voltage\" OR \"lift\" OR \"covering\" perfect matchings Hamilton cycles Q_n quotient coset graph linear code"
18. WebSearch: "mathoverflow 1-factorization hypercube union of 1-factors connected". No MathOverflow thread found.
Not accessed: Google Scholar, zbMATH (no direct engine), Gochev-Gotchev full text, Gross-Tucker book text (theorem number unverified), MathOverflow direct search.

## SOURCES CHECKED
- arXiv:2607.15609 (Lambard): SAT + Kempe beam search, no quotient or lift, nothing on r(d).
- arXiv:1811.06389 (Behague): product Q_k x Q_l construction using Stong's directed Hamilton decomposition, no quotient or voltage. Question 5 defines r(d).
- arXiv:2508.15698 (Hollom-Randall Shaw): random square swaps at Hamming-code sites; not invariant, no lift; r = O(log d) for d >= 3000.
- arXiv:2310.18163 (Leader-60): restatement only.
- ResearchGate entry for Gochev-Gotchev 2010: metadata only; its construction is described secondhand as a product type.
- arXiv:0705.0193 (Abdollahi): 1-factorizability of Cayley graphs, irrelevant to connectivity.
- arXiv:1104.0081, 1009.5795, etc. (Hamiltonicity of Cayley graphs): the Factor Group Lemma, the Hamilton-cycle analogue of the covering lemma, is a standard technique.
- Wikipedia "Voltage graph"; S0195669821000056 "Generalised voltage graphs"; arXiv:2602.20996. These state the Gross-Tucker connectivity criterion for derived graphs.
- arXiv:2609.09225 (Potapov survey 2026): nothing specific found in the accessible part.
- EJC v31i4p62 (connected 1-factorisations of complete 3-uniform hypergraphs): a different notion and setting.
- OpenAlex and Semantic Scholar forward citations of all three key papers: no new r(d) result.

## NOTES
- In the writeup, present the covering lemma as "standard (Gross-Tucker 1987, Sec. 2.5; cf. covering space theory)". Credit r(6) = 3 to Lambard's certificate, and r(3), r(4) to Behague's K_{2,2} / trivial.
- Not every lifted factorization of Q_d with d up to 54 is distinct in nature. The novelty is the existence statement r(d) = 3 for d <= 54, which is unpublished. It is not a theorem for all d. Hollom-Randall Shaw's open question (is r(d) bounded?) remains open.
