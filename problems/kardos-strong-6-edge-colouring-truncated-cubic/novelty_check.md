# Novelty re-check: kardos-strong-6-edge-colouring-truncated-cubic

Date: 2026-11-27. Mode: Section 6.2 novelty re-check of the claims in `compute/report.md` and
`attempts/01-reduction-and-class1.md` (as verified in `verification.md`).

## Verdicts per claimed item

| # | Claim | Verdict |
|---|---|---|
| 1 | Exhaustive: chi'_s(T(G)) = 6 for all connected simple cubic G, n <= 22; all bridged simple G, n <= 24 (all simple 1-poles <= 19 vertices good) | **NEW** |
| 2 | Bridge lemma: T(G) good iff both (augmented) 1-pole sides good | **ROUTINE** (not stated anywhere for 6 colours / truncations, but the argument is the standard cut-edge gluing-by-colour-permutation: Kostochka et al. 2016 Lemma 5; Lin-Lin 2023 Lemma 3.3; two lines given L-R Lemma 2.1) |
| 3 | 2-edge-cut reduction (ladder decomposition, rung operator, w-gadget) => min counterexample to (B) is 3-edge-connected or P+bridge+Z5; to (C) 3-edge-connected unless smaller bridged (B)-counterexample | **PARTLY KNOWN + ROUTINE; residual NEW** — k = 0 case is exactly Labbate-Romaniello Lemma 2.2; the w-gadget (new vertex adjacent to both poles) is the construction of Kostochka et al. 2016 Lemma 6; the new part is the simple-class bookkeeping (ladders with k >= 1 rungs, the 12-kind state analysis, Phi^k(C) ⊇ C for k >= 2, the single-rung case) and the resulting Theorems B/C, which appear nowhere in the literature |
| 4 | "Paired colouring" reformulation for class-1 bases + computational evidence | **KNOWN framework / ROUTINE generalisation** (L-R Lemma 3.5 already uses colour set {0,1,2}x{0,1}, type-indexed ports and per-vertex permutations pi_b; the attempt itself notes this); graph form (Lemma 3.2), matching criterion (Lemma 3.3) and the computational evidence (n <= 18) are **NEW but minor** |

Summary (3 lines):
- No prior computation beyond 4-vertex (multigraph) bases exists (Tanwar); L-R report none; no tracker/HoG data: item 1 is NEW and is the main contribution.
- The bridge lemma and w-gadget are standard strong-edge-colouring reduction tricks (Kostochka et al. 2016, Lemmas 5-6; Lin-Lin 2023 Lemma 3.3), and the k=0 2-cut gluing is L-R Lemma 2.2; only the simple-graph ladder/rung analysis and Theorems B/C are new.
- Paired colourings generalise L-R's bipartite (type,bit) formula; reformulation routine, data new. Problem remains OPEN in both versions (B) and (C).

## Detailed findings

### Labbate-Romaniello, arXiv:2610.41950 (v1 30 Oct 2026, v2 12 Nov 2026; both PDFs read via pdftotext, v1/v2 diffed on keywords)
- **Lemma 2.1** (interface criterion: c_u(e)=c_v(e), P_u(e) ∩ P_v(e) = ∅; equivalently I_u ∩ I_v ⊆ {h_u(e),h_v(e)}), also stated for augmented truncations of cubic *poles* with dangling half-edges. The attempt's Lemma 0.2 = this (attempt acknowledges). The attempt's pole/augmented-truncation setup is L-R's (v2 Sec. 2.1, "cubic poles", "augmented truncation", "signature").
- **Lemma 2.2** (v2): P, R disjoint *loopless cubic multigraphs* with good truncations, e=uv in P, f=xy in R; G = P ⊔ R − e − f + uy + xv is good. NB: the caller's description "handles 2-edge cuts where both closures are simple" is inaccurate — it is stated for loopless multigraph closures. Consequence: in the **multigraph** setting (L-R's own open question: bridgeless loopless multigraphs ≠ M0), every 2-edge cut whose closures are good reduces immediately, so the ladder/rung machinery of the attempt is needed *only* because the attempt insists on staying inside simple graphs (closures of shores with adjacent poles create a digon). This is the honest scope of the novelty of item 3.
- **No bridge lemma.** "bridge" occurs only in: the bridgeless hypothesis, Tanwar's example has a bridge, Lemma 3.16(i) (bipartite cubic graphs are bridgeless), skeleton/J bridgeless in Sec. 4, Cor. 4.11 (double truncations T(T(Q)) good even for bridged Q). No statement reducing bridged G to 1-poles.
- **Claw-free proof (Sec. 4) does not use boundary-state sets.** It uses a block decomposition (triangles, induced diamonds, parallel-edge blocks B), suppresses chains to get a skeleton T(Q), colours via Brooks-type 3-vertex-colouring (Prop. 4.8, Lemma 4.10), and re-inserts chains using explicit fixed colourings: Lemma 4.3 (diamond 2-pole realises (c,V) at one tip and (c,U) at the other), Lemma 4.4/Cor. 4.6 (chains of diamonds/B's inserted on an edge, "unless the chain consists of a single B"). Prop. 2.3 (block B forces distinct outside colours c ≠ d) is the multigraph analogue of the attempt's observation that a single rung is the hard case (Phi(C) has no a=b state) — same phenomenon, different gadget. No 12-kind classification, no rung operator, no ladder decomposition.
- Bipartite proof (Sec. 3): uses 2-edge cuts only with chosen simple closures (Lemma 3.18) and Lemma 2.2; minimum-counterexample structure Lemma 3.22 only for the bipartite theorem.
- **No computation** reported (no SAT/enumeration). Only explicit hand tables (Heawood, K4, diamonds).
- Concluding remarks (v2): open question is the bridgeless loopless multigraph version.

### Tanwar, arXiv:2607.23462v1 (full text read)
- No reductions; lower bound via subgraph restriction only (Q ⊆ H), i.e. only the trivial (⇒) direction of a bridge lemma, never stated as an equivalence.
- Computation range: only diamond-free claw-free cubic graphs on < 18 vertices, i.e. bases with <= 4 vertices (T(K4) and T(C4 with two doubled edges)); plus Tutte 8-cage. Ancillary verify.py. Nothing for simple bases beyond K4.

### Lin-Lin, arXiv:2207.10264 (Graphs Combin. 39 (2023) 58) (PDF grepped/read relevant parts)
- Lemma 3.3: cut vertex in claw-free cubic G ⇒ chi'_s <= 7, by colouring both sides and permuting colours on one side (plus SDR). This is the same cut-gluing idea as the attempt's bridge lemma, for 7 colours. Other reductions: 4-cycle with chord, induced 4-cycle, induced even cycle (Lemmas 3.4-3.6) — vertex-deletion reductions, no 2-edge-cut / boundary-state analysis.

### Kostochka, Li, Ruksasakchai, Santana, Wang, Yu, "Strong chromatic index of subcubic planar multigraphs", arXiv:1507.08959 (EJC 51 (2016)) (PDF grepped/read Lemmas 5-6)
- Lemma 5: minimal counterexample has no cut-edge — colour the two sides (each with the bridge attached) and permute colours to merge. = attempt's bridge lemma technique.
- Lemma 6: 2-edge cut {u1w1,u2w2} that is a matching is reducible: G_u = H_u + new vertex w adjacent to u1,u2 (and symmetric), colour by minimality, permute and merge. **This is the attempt's "w-gadget" construction** (D + w). So the w-gadget idea is standard; the attempt's contribution is proving it suffices for the 6-colour/truncation single-rung case via the kind analysis (Lemma 2.3 + F2).

### Han-Cui (J. Appl. Math. Comput. 69 (2023) 2503-2508) and Lv-Li-Zhang (Graphs Combin. 38 (2022) 63)
- NOT ACCESSED in full (Springer paywall; WebFetch redirected to login). From abstracts/secondary descriptions (L-R, Tanwar, C&C list): Han-Cui is an explicit colouring of truncated prisms; Lv-Li-Zhang proves <= 8 for claw-free subcubic. Neither is described anywhere as containing cut reductions or computations relevant to items 1-3. Low risk, but unverified first-hand.

### Andersen 1992 / Horák-He-Trotter / Hocquard-Valicov etc.
- Not read in full this session. The general subcubic strong-edge-colouring literature (as exemplified by Kostochka et al. 2016, Lin-Lin 2023) treats cut-edges and 2-edge-cuts by routine minimal-counterexample gluing; this makes items 2 and the w-gadget part of 3 ROUTINE regardless of what Andersen specifically wrote.

### Computational literature
- No paper/database found reporting chi'_s(T(G)) for families of simple cubic G. House of Graphs search: no truncation strong-index data. Computational strong-chromatic-index work found (Lužar et al., arXiv:2101.04768 and 2410.01049) concerns cubic/subcubic graphs of girth >= 5/6 (7-colourability), not truncations (which have girth 3).
- trureturing GitHub tracker: no issue for C&C 2025 Problem 4.1 (only #20235 for Problem 5.1 of the same list).
- Pith review of Tanwar (pith.science/paper/2607.23462): explicitly suggests "systematic generation of simple cubic bases and their truncations" as a route; reports no such work done.

### Forward citations (Semantic Scholar API, 2026-11-27)
- arXiv:2610.41950 -> only 2611.16649 (Hao-Liu-Romaniello, 2-homogeneous colourings; unrelated).
- arXiv:2607.23462 -> only 2610.41950.
- arXiv:2207.10264 -> 2610.41950, 2607.23462, 2511.02892, Han-Cui 2023, Chen-Tan-Zhang 2025 (rich-neighbor), Chen et al. DM 2026 ((1,2^5)-packing), DAM 2025 rich-neighbor; none relevant.
- arXiv:2511.02892 -> HTTP 429 (rate-limited), not retrieved this session (earlier lit_check: none indexed).

## QUERIES RUN (all 2026-11-27)
- curl arXiv PDFs: 2610.41950v1, 2610.41950v2, 2607.23462v1, 2207.10264, 1507.08959 (all retrieved, pdftotext).
- grep in L-R v1/v2: bridge|cut|lemma|state|signature|comput|SAT|vertices; bridge|cut-edge|computer|computation|exhaust|nauty|geng|House of Graphs; section/lemma index.
- arXiv API (sorted by submittedDate desc): abs:"strong chromatic index" AND abs:truncation -> 2610.41950, 2607.23462; abs:"strong edge" AND abs:truncation -> 2607.23462; abs:"strong edge" AND abs:"claw-free" -> 2607.23462; abs:"strong edge" AND abs:subcubic -> 2611.22254, 2610.21868, 2607.23462, older (none relevant); abs:"strongly 6-edge" -> 2607.23462, 1808.01214; all:"diamond-free" AND all:strong -> 2607.23462 + unrelated; abs:"strong edge" AND abs:cubic -> nothing new; abs:truncated AND abs:cubic AND abs:coloring -> nothing relevant.
- WebSearch: "strong edge-colouring truncation cubic graph Kardoš 6 colours 2026" -> L-R, Tanwar, C&C list only.
- WebSearch: "\"truncation\" \"strong chromatic index\" cubic graph simple bridge counterexample" -> same + unrelated.
- WebSearch: "Han Cui \"A note on strong edge-coloring of claw-free cubic graphs\" truncated prism abstract" -> metadata only.
- WebSearch: "strong chromatic index all cubic graphs computer enumeration up to vertices House of Graphs" -> girth>=5/6 computations only.
- WebSearch: "github trureturing open problems Kardos strong edge colouring truncation" -> no issue for this problem.
- gh search issues --repo the-omega-institute/trureturing: "Kardos", "truncation strong", "2511.02892", "strong edge", "diamond-free", "claw-free cubic", "Problem 4.1", "2607.23462", "2610.41950", "truncation" -> none relevant (only #20235, Problem 5.1).
- WebSearch: "strong edge coloring cubic graph \"2-edge-cut\" reduction minimal counterexample boundary colourings multipole" -> nothing new for truncations.
- WebSearch: "Kostochka Li Ruksasakchai Santana Wang Yu \"strong chromatic index of subcubic planar multigraphs\" ..." -> arXiv:1507.08959 (then read Lemmas 5-6).
- WebFetch: pith.science/paper/2607.23462 -> review, no follow-up results.
- WebFetch: Springer pages for Han-Cui (10.1007/s12190-023-01847-x) and Lv-Li-Zhang (10.1007/s00373-022-02467-1) -> login redirect, NOT ACCESSED.
- Semantic Scholar citations API: 2610.41950, 2607.23462, 2207.10264 (ok); 2511.02892 (429).
- NOT ACCESSED: Google Scholar, zbMATH, MathOverflow (no relevant thread surfaced via web search).

## NOTES
- Statement scope: L-R Lemma 2.2 is stated for loopless multigraph closures, so for L-R's bridgeless-multigraph question the "minimum counterexample is 3-edge-connected" reduction is essentially immediate (modulo closures equal to M0, i.e. a single block B on one side). The attempt's Theorems B/C are new precisely because they stay within simple graphs (versions (B)/(C)); any writeup must say so and credit L-R Lemma 2.2 for k = 0 and Kostochka et al. Lemma 6 for the w-gadget idea.
- The bridge lemma should be presented as "routine (cf. Kostochka et al. 2016 Lemma 5, Lin-Lin 2023 Lemma 3.3)"; its consequence "(B) for bridged graphs ⇔ every simple 1-pole is good" and its explanation of Tanwar's example (two bad multigraph 1-poles) are worth stating but are not deep.
- Paired-colouring Lemma 3.1: credit L-R Lemma 3.5 as the special case; the pi ≡ id case is the pull-back along a covering of K4 (folklore).
- Item 1 is the genuinely new, citable contribution (with independent pipelines, DRAT-verified control).
