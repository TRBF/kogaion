# Literature check: hahn-rainbow-connection-dirac-rc2
Date: 2026-11-27

VERDICT: OPEN (confidence high for both the c=0 question and the "some constant c" question)

## CITATION(S)
- Original source of the question: Y. Caro, A. Lev, Y. Roditty, Zs. Tuza, R. Yuster, "On rainbow connection", Electron. J. Combin. 15 (2008) #R57. Concluding remarks: "Clearly, if delta(G) >= n/2 then diam(G)=2, but we do not know if this guarantees rc(G)=2" and **Problem 4.3: Determine the minimum degree threshold that guarantees rc(G)=2.** Theorem 1.5: non-complete G with delta >= n/2 + log n has rc(G)=2 (random 2-colouring). So the question dates to 2008, not 2024.
- Repeated in: Li–Shi–Sun survey, Graphs Combin. 29 (2013) (arXiv:1101.5747), Problem 2.47; Chartrand, "Highly irregular", Graph Theory: Favorite Conjectures and Open Problems 1 (2016) (question attributed to X. Li); J. Gimbel, "A conjecture on rainbow connectivity", ITI Series 2024-687 (conjectures an affirmative answer for some constant c; reproves the log bound: delta >= n/2 + log2(n) - 1 gives rc <= 2; his author's note says he later found the same work in [CLRTY]).
- Problem list entry: Barát, Cambie, Hahn, Mattiolo, Onderko, Schiermeyer, Tuza, "Open problems of the 32nd Workshop on Cycles and Colourings", arXiv:2411.10046. **Problem 4.1 (Geňa Hahn)** under the heading "A conjecture on rainbow connectivity". I checked the exact wording against the PDF text, and it matches statement.md. That entry cites only Gimbel's result.
- Latest partial progress: J. Barát, S. Boyadzhiyska, A. Freschi, "Rainbow connecting 2-colorings of super-Dirac graphs", arXiv:2609.11437v1 (10 Sep 2026). Their Question 1.1 is the c=0 case, which they call "still wide open". Their Conjecture 6.1 is the constant-c case, of which they say "It is not known whether there exists a constant c>0 ...". Barát also gave a talk, "Rainbow connecting coloring of Dirac graphs II", at the 34th Cycles & Colourings workshop (Nový Smokovec, Aug 30–Sep 2026). The abstract quotes Problem 4.1 and reports only partial cases.

## WHAT REMAINS OPEN
1. (c=0) Does every non-complete G with delta(G) >= n/2 have rc(G)=2? Equivalently, is there a red/blue edge-colouring in which every non-adjacent pair has a common neighbour w with uw and wv coloured differently?
2. (constant c) Is there an absolute constant C with delta >= n/2 + C implying rc <= 2? This is BBF Conjecture 6.1 and Gimbel's conjecture. The best general bound is still the additive log2 n term.
3. BBF also pose: an Ore-type version (Q6.3: deg u + deg v >= n for every non-adjacent pair, which would be stronger than Q1.1); epsilon-close to K_{n,n} or 2K_n (Q6.4); robust expanders (Q6.5); Dirac circulant/Cayley graphs (Q6.6, Q6.7); and src <= 2 for delta >= (n-1)/2 (Q6.8).

## BEST KNOWN BOUNDS / PARTIAL RESULTS
- delta >= n/2 + log2 n implies rc <= 2 [CLRTY 2008, Thm 1.5]. Gimbel 2024 gives n/2 + log2 n - 1. BBF Lemma 2.1 strengthens this: random colouring rainbow-connects every pair with at least 2 log2 n common neighbours.
- delta >= n/2 - 1 + log_k n implies rc <= k (arXiv:1110.1268, "Note on rainbow connection number of dense graphs").
- delta >= (n-1)/2 (indeed diameter 2 with delta >= C log n) implies rc <= 3 for n sufficiently large [Chakraborty–Fischer–Matsliah–Yuster, JOCO 2011; survey states 8 log n]. For small n this does not apply directly. Li–Li–Liu (Discrete Math 2012) give rc <= 5 for bridgeless diameter-2 graphs.
- BBF 2026, all for n sufficiently large:
  - Thm 1.6: on 2n vertices with delta >= n, if there is a balanced partition where every vertex has at most sqrt(n)/3 neighbours in its own part (close to K_{n,n}), then G is rc2.
  - Thm 1.7: same setting, but at most (1/8) log2 n neighbours in the opposite part (close to 2K_n), gives rc2.
  - Thm 1.9: an Ore-type condition sigma_2 >= n - 1 + C (C >= 4), plus a bipartition in which same-side non-adjacent pairs have at least n^{8/(2C+1)} common neighbours, gives rc2. Cor 1.10 applies this with delta >= n + 2 on 2n vertices.
  - Thm 1.11: delta >= (n-1)/2 gives a 2-colouring in which all but o(n^2) pairs are rainbow-connected (the asymptotic version, fully resolved).
- Sharpness of n/2: BBF note that the circulant C_{4k+1}^k (powers 1..k of the cycle) is 2k-regular, so delta = (n-1)/2, and has rc >= 3. This kills delta >= (n-1)/2 for n ≡ 1 (mod 4). Gimbel gives further constructions: K_{m,m} minus an edge (delta = n/2 - 1, diameter 3), and an odd-order construction with delta = (n-1)/2 and rc > 2. So for odd n the question needs delta >= (n+1)/2, and the threshold n/2 is exactly tight. Note: statement.md's "delta >= n/2 - 1 does not suffice" is weaker than what is known.

## COUNTEREXAMPLES
No graph with delta >= n/2 and rc = 3 is known or claimed in any source I found. BBF write "we tend to believe that Question 1.1 should have an affirmative answer".

## SMALL-n / COMPUTATION
- No published exhaustive search over graphs with delta >= n/2 exists, as far as I found. BBF mention only "computational experiments ... for small groups" on generator-based colourings of Cayley/circulant graphs (Q6.7). Those are not exhaustive over all graphs, and they report no counterexample.
- The literature therefore verifies nothing beyond the log bound. Gimbel/CLRTY cover only delta >= n/2 + log2 n - 1, which reaches non-complete graphs from about n = 8 onward. For n >= 6 the band n/2 <= delta < n/2 + log2 n - 1 is unverified in print. In practice the smallest unverified n is about 6, apart from trivial hand checks for n <= 5.
- Local tooling exists for doing this: /data/code/conjecturesgobrr/tools/nauty2_8_9 (geng) and kissat/cadical. The problem's compute/ directory is currently empty.

## AI claims
None found (searched for AlphaEvolve/GPT/Gemini plus rainbow connection Dirac).

## QUERIES RUN (all 2026-11-27)
1. WebFetch arxiv.org/abs/2609.11437; arxiv.org/html/2609.11437; full PDF downloaded and read (pdftotext)
2. WebFetch arxiv.org/abs/2411.10046 and PDF (pdftotext; Problem 4.1 located)
3. WebSearch: "rainbow connection number 2 minimum degree n/2 Dirac graph rc(G)=2"
4. WebSearch: Kemnitz Schiermeyer "graphs with rainbow connection number two"
5. WebSearch: "rainbow connection" "minimum degree" "n/2" Barát Boyadzhiyska Freschi super-Dirac
6. WebFetch iti.mff.cuni.cz/series/2024/687.pdf (Gimbel; read via pdftotext)
7. WebFetch candc.upjs.sk/documents/c&c2026www.pdf (C&C 2026 abstracts; read via pdftotext)
8. WebFetch math.haifa.ac.il/raphy/papers/rainbowconnect.pdf (CLRTY; read via pdftotext)
9. WebSearch: "rainbow connection" Dirac graphs "rc2-coloring" OR "rainbow connected" 2-coloring minimum degree half 2026
10. WebSearch: "rainbow connection number" "δ(G) ≥ n/2" "rc(G) ≤ 2" open problem conjecture
11. arXiv API: abs:"rainbow connection" (sorted by date, 40 results); abs:rainbow AND abs:Dirac; abs:"rainbow connected"; abs:"rainbow connectivity"; abs:"rainbow path" AND abs:"minimum degree"
12. arXiv API: abstracts of 2603.09770, 2611.01020, 2609.18740
13. WebSearch: rainbow connection number two dense graphs small order computer search minimum degree half counterexample
14. WebSearch: Dirac graph rainbow connection AI solved / AlphaEvolve / GPT rc(G)=2
15. WebFetch arxiv.org/abs/1110.1268
16. arXiv PDF 1101.5747 (Li–Shi–Sun survey), grep for the relevant problems
17. Semantic Scholar API (citations of 2609.11437, 2411.10046): **rate-limited (HTTP 429), not accessible**. The 2411.10046 citations call returned an empty list once.
18. OpenAlex: forward citations of CLRTY (W1495730785) from 2023 on; search for BBF, Gimbel, and the C&C list. BBF has 0 citations, the C&C list has 0, Gimbel is not indexed.
Google Scholar and zbMATH were not queried directly (no API access), so this is a gap. OpenAlex citations plus the arXiv listing searches stand in for them.

## SOURCES CHECKED
- arXiv:2411.10046: Problem 4.1 (Hahn), wording matches statement.md, cites Gimbel only.
- arXiv:2609.11437 (BBF, Sep 2026): partial results as above; c=0 question "wide open"; constant c is Conjecture 6.1; no counterexample.
- ITI 2024-687 (Gimbel): conjecture plus log bound plus constructions showing delta = n/2 - 1 and (n-1)/2 fail.
- EJC 15 #R57 (CLRTY 2008): origin, Problem 4.3, Thm 1.5.
- arXiv:1101.5747 (Li–Shi–Sun survey): Problem 2.47 restates it; notes rc <= 3 for delta >= n/2 via CFMY.
- arXiv:1110.1268: delta >= n/2 - 1 + log_k n implies rc <= k.
- C&C 2026 booklet (candc.upjs.sk): Barát talk abstract, partial results only.
- arXiv 2603.09770 (Maker-Breaker rainbow connectivity), 2611.01020 ((1,2)-rainbow connection, spanning trees), 2609.18740 (rainbow path covers): not relevant.
- OpenAlex forward citations of CLRTY, 2023–2026 (20 papers): none addresses the n/2 threshold except BBF.

## NOTES
- Exact statement: deciding rc(G)=2 is NP-complete in general (CFMY), but the instance-level check is a straightforward SAT problem.
- For odd n, "delta >= n/2" means delta >= (n+1)/2. The C_{4k+1}^k example shows delta = (n-1)/2 is genuinely insufficient, so any computation should use geng -d ceil(n/2).
- The BBF Ore-type Q6.3 is a natural stronger target. A counterexample to Q6.3 would not settle Problem 4.1.
- The problem is notable: it has been open since 2008, is restated in the standard survey, and is actively worked on by the Barát group in 2025–2026. Expect competition.
