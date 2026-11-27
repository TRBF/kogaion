# Literature check: lattice-sensitivity-zd-colorings (Aaronson, MO 31482)
Date: 2026-11-27

VERDICT: OPEN (confidence med-high)

CITATION(S):
- S. Aaronson, MO Q31482 (2010-07-12), https://mathoverflow.net/q/31482 (read in full via StackExchange API: 9 answers + all question comments + comments on key answers).
- Hatami, Kulkarni, Pankratov, "Variations on the Sensitivity Conjecture", arXiv 1011.0354, Sec. 4.6 (Question 4.6.2 + Gray-code reduction: lattice question => sensitivity conjecture, s(C) <= 2 s(f)).
- M. Boppana, "Lattice Variant of the Sensitivity Conjecture", arXiv 1207.1824 / ECCC TR12-089 (2012).
- H. Huang, Annals 190 (2019) 949-955 (hypercube sensitivity theorem) -- does NOT settle the lattice version.

STATUS EVIDENCE:
- Explicit post-Huang statement on the thread: comment by domotorp, 2019-07-03, replying to a "Solved" comment (Turbo, 2019-07-02, linking Aaronson's Huang blog post): "the original problem has been solved that motivated this question - as far as I can tell this question is still open." No later answer/comment on the thread (latest answer is j.c.'s 2019-07-02 Huang announcement, which addresses only the Boolean conjecture).
- Aaronson's Huang post (scottaaronson.blog/?p=4229, pages 1-4 of comments scanned) contains no mention of the lattice / Z^d question.
- Forward citations of Boppana 1207.1824 (Semantic Scholar): only 2016-2019 Boolean-sensitivity papers (Tal; Bafna et al. read-k; Li-Sun k-uniform hypergraph; Ambainis et al. sensitivity vs certificate; Ben-David low-sensitivity functions). None addresses the lattice question. No post-Huang paper on arXiv (API search abs:"sensitivity conjecture" AND abs:lattice returns only Boppana) or zbMATH treats it.

WHY HUANG DOES NOT TRIVIALLY SETTLE IT:
- Direction lattice => Boolean is Aaronson's (Gray code / mirrored blocks). The converse (Boppana Thm 5) maps a nontrivial colouring with min-width k (k = max over axes of the distance to the first blue axis point; Boppana phrases it as min over admissible k) to a block-symmetric Boolean f with bs(f) >= d and s(f) <= k * s(C). The factor k is unavoidable in that reduction: at a point with z_i ones in block i, all z_i (or b_i - z_i) bits of block i are sensitive.
- Plugging Huang (bs(f) <= s(f)^4, in fact bs <= deg^2 <= s^4) into Boppana's reduction gives d <= (k s(C))^4, i.e. s(C) >= d^{1/4}/k. This is an (apparently unpublished, folklore-level) improvement of Boppana's Theorem 6 bound s >= (1/e^2) d^{1/k}*... but is still NOT uniform in k. For colourings with min-width growing with d, nothing polynomial is known.
- Huang-type induced-subgraph theorems for products of paths/trees (Zeng-Hou JGT 2024; Hong-Wu-Xia arXiv 2610.09483; Hamming-graph versions arXiv 2409.16141, 2505.08951) concern induced subgraphs with > alpha(G) vertices on FINITE products; the Z^d nontriviality condition (origin red, a blue point on each axis) is a different, "block-sensitivity-type" hypothesis. None of these papers mentions Aaronson's lattice question (grepped: no "Aaronson", "lattice", "Boppana").

BEST KNOWN BOUNDS/PARTIAL RESULTS:
- Upper: colourings with d = 2s^2 - s (domotorp d=6,s=2 on MO; Boppana Thm 3 general), so s(C) can be O(sqrt d). Also Rubinstein's function via Aaronson's reduction gives O(sqrt d).
- Optimality of d = 2s^2 - s for "d blue axis-parallel affine subspaces" (domotorp, Turan argument), for "repeated" and "sliced" colourings (Boppana Thm 7; Palvolgyi Thm 9: d <= s_R(2 s_B - 1)).
- domotorp/Csorba/Radoicic conjecture d <= (2R-1)B (R,B = red/blue axis-sensitivities), proved only when R=1 or B=1.
- Lower: monotone/convex blue region gives s >= d (Arkhipov). Bounded min-width k: s >= (1/k)(d/c_k)^{1/k} (Boppana via Kenyon-Kutin); with Huang, s >= d^{1/4}/k (folklore corollary, not found in print).
- d=3: minimum sensitivity is 2. Small cases (d=5? d=7 with s=2?) were discussed but not settled on MO in 2010-11 (domotorp: "I still know nothing about d=7").
- General unconditional lower bound: I found NO source proving even s(C) -> infinity as d -> infinity for arbitrary nontrivial colourings (Boppana calls his min-width-dependent bound "the first non-constant lower bound"). Scout's claim "only trivial bounds known in general" appears accurate.

WHAT REMAINS OPEN: Whether every nontrivial colouring of Z^d has s(C) >= d^{Omega(1)} (Aaronson asks for k sqrt d). Strictly stronger than the (now proved) Sensitivity Conjecture.

QUERIES RUN (2026-11-27):
1. WebFetch mathoverflow.net/questions/31482 -- BLOCKED (tool cannot fetch MO); used api.stackexchange.com instead.
2. StackExchange API: /questions/31482/answers (all 9), /questions/31482/comments, /answers/{335247,70455,31855,69831}/comments.
3. Web: "sensitivity two-colorings integer lattice Z^d Aaronson lower bound"
4. Web: Boppana "lattice variant of the sensitivity conjecture"
5. Web: "Aaronson lattice variant sensitivity conjecture Z^d after Huang open"
6. Web: "sensitivity functions on product of paths grid [m]^n Huang theorem generalization lattice coloring"
7. Web: "scottaaronson.com blog sensitivity conjecture proved Huang 2019 lattice"
8. Web: "non-trivial coloring" lattice sensitivity "min-width" OR "Aaronson's question" 2021-2025
9. Web: "sensitivity" "integer lattice" two-coloring "blue point on each axis" polynomial lower bound proof
10. Web: Aaronson MathOverflow 31482 sensitivity lattice solved AI OR GPT OR AlphaEvolve
11. Semantic Scholar API: citations of arXiv:1207.1824 (survey 1011.0354 citation query rate-limited 429 -- NOT checked).
12. arXiv API: all:sensitivity AND all:lattice AND all:coloring; abs:"sensitivity conjecture" AND abs:lattice.
13. zbMATH: "sensitivity lattice coloring Aaronson" -> only Boppana.
14. Full-text grep of PDFs: 2004.13231, 2409.16141, 2505.08951, 2610.09483, 2412.04461, 2603.15617, 2511.02864, 2609.15289, 1011.0354; scottaaronson.blog/?p=4229 (+cpage 2-4).
Not accessed: Google Scholar "cited by" (no access); Semantic Scholar citations of the HKP survey (rate-limited); Gowers' 2010 polymath-news post and Aaronson ?p=453 comment thread (2010, pre-dates everything relevant).

SOURCES CHECKED:
- MO 31482 (via API): no solution; domotorp 2019-07-03 says still open after Huang.
- arXiv 1207.1824 (Boppana): d=2s^2-s construction, reverse reduction with min-width factor, min-width-dependent lower bound; calls problem open.
- arXiv 1011.0354 (HKP survey) Sec 4.6: states question, reduction to sensitivity conjecture.
- scottaaronson.blog/?p=4229: Huang post, no lattice mention.
- arXiv 2004.13231 (Quantum implications of Huang): no lattice mention.
- arXiv 2610.09483, 2409.16141, 2505.08951, 2412.04461: Huang-type results for product graphs / m-ary functions; no mention of the Z^d question; different nontriviality condition.
- arXiv 2511.02864, 2603.15617, 2609.15289 (AI-for-math): no mention.
- windowsontheory.org 2019 Huang post (search snippet only): Boolean conjecture only.

NOTES:
- Statement on file matches Aaronson's original verbatim. Nontriviality: origin red AND at least one blue point on each of the d coordinate axes (either direction). s counts differently-coloured neighbours (up to 2 per axis); axis-sensitivity r satisfies s <= r <= 2s and the two are interchangeable up to factor 2 by a 2^d blow-up (Boppana Sec 2.1).
- Tractability: the natural line is to remove the min-width dependence in Boppana's reduction (e.g. find a sub-lattice/compression where each axis reaches blue within O(1) steps without blowing up sensitivity) and then apply Huang. A Huang-style signed-adjacency argument directly on Z^d needs a substitute for the "> half the vertices" hypothesis; the nontriviality condition is a block-sensitivity-like hypothesis, so it is essentially "Huang for block sensitivity on grids", which is where the difficulty lies (Huang's own route to bs goes through degree, which has no clean Z^d analogue).
- No AI-assisted claims found.
