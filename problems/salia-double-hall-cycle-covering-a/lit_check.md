# Literature check: Salia's double-Hall cycle conjecture (BCC30 Problem 30.19)

VERDICT: OPEN (confidence high; forward citations traced for all four core papers)

CITATION(S):
- Source: P. J. Cameron (ed.), Problems from BCC30, arXiv:2409.07216, Problem 30.19 "Cycles in bipartite graphs", presented by Nika Salia. Verbatim: for D ⊂ A, N̂(D) = vertices with >=2 nbrs in D; "Suppose that for all D ⊂ A with |D| >= 2, |N̂(D)| >= |D|. Then G contains a cycle of length 2|A|." (Here "⊂" must mean ⊆ — D = A included; with strict inclusion the statement is false already for |A| = 2.)
- Original: N. Salia, *Extremal problems for paths and cycles*, PhD thesis, CEU, 2021 (as cited by both follow-up papers). Proposed at the 13th Emléktábla Workshop.
- Barát, Grzesik, Jung, Nagy, Pálvölgyi, "The double Hall property and cycle covers in bipartite graphs", arXiv:2310.02909, Discrete Math. 347(9) (2024) 114079 (zbMATH 1541.05093).
- Chen, Lavrov, Ma, Su, Vandenbussche, "Bipartite graphs with the double Hall property", arXiv:2502.10903v2 (25 Aug 2025), Frontiers in Combinatorics and Number Theory 1 (2026) 38–59, doi 10.3934/fcnt.2026005.
- Kostochka, Lavrov, Luo, Zirlin, "Conditions for a bigraph to be super-cyclic", EJC 28(1) (2021) P1.2, arXiv:2006.15730.
- Aurichi, Magalhães Júnior, Zdomskyy, "On cycle covers of infinite bipartite graphs", arXiv:2504.02816 (Apr 2025).
- Lavrov, Vandenbussche, "A Hall-type condition for path covers in bipartite graphs", arXiv:2310.05248, EJC 2024.

EXACT STATEMENT (pinned): G=(A,B) finite bipartite, |A|>=2, |Λ²(S)| >= |S| for all S ⊆ A, |S|>=2 ("dHp"). Conclusion: a cycle C with A ⊆ V(C) (equivalently a cycle of length exactly 2|A|, since a bipartite cycle of length 2|A| has exactly |A| vertices on side A). Barát et al.'s Problem 1.1 is the "every subset X ⊆ A, |X|>=2, is the A-trace of a cycle" form; they note it is equivalent (dHp is hereditary to subsets of A), so it suffices to cover A. Equivalent rainbow form (Barát et al. Problem 2.1): colour K_n (n=|A|) by assigning each b∈B the clique on N(b); if every vertex set X, |X|>=2, sees >=|X| colours inside it, then there is a rainbow Hamiltonian cycle.

BEST KNOWN BOUNDS / PARTIAL RESULTS:
- Covering 2-factor of A always exists (Barát et al. Thm 3.2, via Lovász's parity-factor theorem).
- True if every b∈B has deg(b) ∈ {2, |A|} (Barát et al. Thm 2.6, Gallai–Milgram); extended to deg(b) ∈ {2, |A|-2, |A|-1, |A|} (Chen et al. Thm 1.9).
- True for n large if all deg(b) <= sqrt(n)/4 (Barát et al. Thm 2.5, via Albert–Frieze–Reed rainbow Ham cycles). So the bottleneck is B-vertices of large degree.
- Small |A|: Kostochka et al. conjecture (snp: |Λ²(S)|>=|S| and G[S ∪ Λ²(S)] 2-connected, for |S|>=3) is a STRONGER conjecture than Salia's (weaker hypothesis; Chen et al.: "every dHp bigraph with |X|>=3 is also snp", "Salia's conjecture is a weakening of Conjecture 1.1"). KLLZ proved snp ⇒ covering cycle for |X| ∈ {3,4,5,6}; Chen et al. Thm 1.5 extends to |X| = 7 (hand proof, case analysis using "saturated critical" and "snp-minimal" reductions; not computer-assisted). |X|=2 trivial (two common nbrs → C4). HENCE SALIA'S CONJECTURE IS VERIFIED FOR |A| <= 7. (The scout's phrase "verified only for |X|<=7, and that for a slightly weaker variant" is muddled: the variant verified has a weaker HYPOTHESIS, i.e. it is a stronger statement, which implies Salia's for |A|<=7.)
- Chen et al.: Salia "almost equivalent" to Conj 1.6 (dHp, |X|=n > max{2k+1,k(k+1)}, all deg(y) >= n-k ⇒ covering cycle), equivalent to Conj 1.7 (dHp and |Λ(X)| >= |X|+1 ⇒ disjoint Y–Y paths covering X); Conj 1.6 proved for k <= 7 (Thm 1.8).
- Degree constraints: dHp with Δ=d forces n <= d²+1 (biplanes are extremal); random G(n,n,p) dHp threshold p = sqrt((2log n + loglog n + c)/n), above the Hamiltonicity threshold (heuristic evidence for the conjecture).
- Infinite: false for countable graphs in general; true if B is locally finite and A countable (Aurichi et al.).
- Minimum edges of dHp graphs determined up to constant factor (Barát et al. §4).

WHAT REMAINS OPEN: the full conjecture for |A| >= 8 (no proof, no counterexample anywhere); also KLLZ's stronger snp conjecture for |X| >= 8; Conj 1.6 for k >= 8; Conj 1.7; the Lavrov–Vandenbussche path-cover conjecture.

COMPUTATIONAL ANGLE (not done in literature as far as I can find):
- No paper reports a computer search; Chen et al.'s n=7 proof is by hand. n=8 by computer appears untried (no hit for any such claim).
- Natural attack: rainbow formulation. A counterexample is a multiset M of subsets of [n] (each of size >=2; size-1/0 B-vertices are irrelevant) with: for all S ⊆ [n], |S|>=2: #{T∈M : |T∩S|>=2} >= |S|; and no Hamiltonian cycle of K_n admitting an SDR (distinct T_e ∈ M with e ⊆ T_e). Non-existence of a covering cycle is monotone-decreasing under adding edges/B-vertices, so WLOG G is edge-minimal dHp: every B-vertex and every edge is critical, i.e. lies in a tight set S (|Λ²(S)| = |S|) — this bounds multiplicity of each subset type by n and gives a finite search (|B| <= n·(2^n - n - 1) crudely; in practice much smaller — the all-pairs construction has |B| = n(n-1), and Barát et al. lower edge bound + criticality should cut further). Note there is NO obvious a-priori bound like |B| <= n(n-1) proved anywhere; one would need to derive it or rely on criticality.
- For n=8: 247 subset types, 2520 Hamiltonian cycles of K_8; "no rainbow Ham cycle" can be imposed by CEGAR (for a candidate M, check each Ham cycle's SDR via bipartite matching; add a blocking clause for the found rainbow cycle), dHp is 247 cardinality constraints. Symmetry breaking under S_8 needed. Plausibly feasible with SAT/ILP; one can also use the known reductions (Barát Thm 2.6/2.5, Chen Thm 1.9: forbid all-degrees in {2,n-2,n-1,n}; Chen Lemma 2.1 structural facts for saturated-critical/snp-minimal graphs, e.g. deg(x)>=3).
- A stronger and equally checkable target: KLLZ snp conjecture at |X|=8 (would also give Salia at 8).

QUERIES RUN (all 2026-11-27):
1. WebFetch arxiv.org/abs/2502.10903 (abstract/versions)
2. WebSearch: "double Hall property" bipartite cycle Salia conjecture
3. WebFetch arxiv.org/html/2502.10903; downloaded/pdftotext arXiv:2502.10903v2 (full intro + references)
4. WebFetch arxiv.org/abs/2310.02909; downloaded/pdftotext arXiv:2310.02909v2 (full)
5. WebFetch arxiv.org/abs/2504.02816; pdftotext arXiv:2504.02816 (grep)
6. Semantic Scholar API citations: arXiv:2310.02909, 2502.10903, 2504.02816, 2006.15730 (KLLZ), 2310.05248
7. WebFetch arxiv.org/abs/2611.27699, 2508.18555, 2310.05248
8. WebSearch: "Salia's conjecture" cycle covering bipartite 2026
9. WebSearch: "super-cyclic" bigraph Kostochka Lavrov Luo Zirlin conjecture proof ...
10. WebSearch: "double Hall" bipartite graph cycle counterexample OR "proof of Salia"
11. pdftotext arXiv:2409.07216 (BCC30 problems), grep Salia
12. WebSearch: "double Hall property" 2026 arXiv cycle covers super-neighborhood |X| = 8
13. WebSearch: rainbow Hamiltonian cycle clique colouring "at least |X| colors" conjecture Salia AI OR computer search
14. WebSearch: mathoverflow bipartite graph "two neighbours" Hall condition cycle covering one side
15. arXiv API: all:"double Hall"; abs:Salia AND abs:bipartite; abs:"super-neighborhood"
16. zbMATH Open API: "double Hall property"
Not accessed: Google Scholar "cited by" (no direct access; Semantic Scholar used instead). No Open Problem Garden / Erdős-problems entry exists for this problem (not an Erdős problem).

SOURCES CHECKED:
- arXiv:2409.07216 (BCC30 problems) — Problem 30.19 verbatim as above; no partial results stated.
- arXiv:2310.02909 / Discrete Math 2024 — 2-factor theorem; deg ∈ {2,|A|} case; Δ_B <= sqrt(n)/4 for large n; rainbow reformulation; problem stated open; notes Problem 1.1 vs KLLZ Problem 1.2 (their "1.1 implies 1.2" sentence looks reversed vs. Chen et al.; logically KLLZ's (weaker hypothesis) implies Salia's).
- arXiv:2502.10903v2 / FCNT 2026 — snp ⇒ cycle for |X|<=7 (so Salia for |A|<=7); Conj 1.6 for k<=7; Thm 1.9; degree bounds; conjecture open.
- arXiv:2006.15730 / EJC 2021 (KLLZ) — snp conjecture, proved for |X|<=6 (via citation in Chen et al.).
- arXiv:2504.02816 — infinite version: false in general, true for B locally finite + A countable; finite case open.
- arXiv:2310.05248 — related path-cover Hall-type conjecture; not a resolution.
- Semantic Scholar forward citations: of 2310.02909 → {2611.27699 (Fan–Liu, binding numbers, Nov 2026; abstract unrelated), 2508.18555 (Chen et al., strong binding numbers; unrelated), 2504.02816, 2502.10903, 2310.05248}; of 2502.10903 → {2508.18555 only}; of KLLZ → {2502.10903, 2310.05248, 2310.02909, unrelated coloring papers}; of 2504.02816 → infinite-graph conjecture papers 2607.29511, 2609.11534, 2610.02065 (titles unrelated to finite Salia). No resolution among them.
- arXiv API listings: only the three known papers mention "double Hall" in graph theory; only Chen et al. mentions "super-neighborhood".
- zbMATH: Barát et al. indexed (Zbl 1541.05093); nothing newer found.
- No AI-assisted claims (AlphaProof/AlphaEvolve/LLM) found for this problem.

NOTES:
- "⊂" in BCC30 statement must be read as ⊆ (D = A included).
- The statement "cycle of length 2|A|" ≡ "cycle containing all of A".
- Salia's conjecture is a special case (stronger hypothesis) of KLLZ's snp conjecture; any counterexample to Salia is a counterexample to KLLZ too, and a proof of KLLZ for |X|=8 settles Salia at 8.
- Tractability: full proof hard (bottleneck = high-degree B vertices, see Chen's reduction to deg(y) >= n-k); computational extension to |A| = 8 (and maybe 9) via SAT/CEGAR on the rainbow-clique formulation is novel and plausible — that would be a genuine (if modest) new result.
