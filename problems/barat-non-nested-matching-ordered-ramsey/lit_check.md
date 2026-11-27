# Literature check: Barát non-nested matching ordered Ramsey (CC 2025 Problem 1.1)
Date: 2026-11-27

VERDICT: OPEN (confidence high for the general conjecture R(n)=3n-1; medium for "n=6/7 not yet computed", because the small-case checks are unpublished and their exact range is vague)

## Exact definition (pinned from the sources)
- Order the vertices [m]={1,...,m}. Two independent edges ij, st (i<j, s<t) are NESTED if i<s<t<j or s<i<j<t.
  (BGT JGT 2024 Def; BFT Def 1.3: nested = one interval contains the other.)
- A matching is NON-NESTED if no two of its edges are nested. So CROSSING (a<c<b<d) and SEPARATED (a<b<c<d) pairs are both allowed.
- R(n) = R_<(¬Nest-M_n) = the smallest m such that every 2-colouring of E(K_m) on [m] has a monochromatic non-nested matching with n edges.
- Conjecture 2.5 in BGT: R(n) = 3n-1 (i.e. [3n-1] always works). Multicolour/asymmetric generalisation: Conjecture 2.8 (Cockayne–Lorimer analogue),
  R*(k,l) := min m forcing red non-nested M_k or blue non-nested M_l; conjectured R*(k,l) = k+2l-1 for k<=l (CL form m = sum(n_i-1)+n_t+1).
- The workshop text asks for the general n (no particular n=7,8 is singled out). "n=7,8" is NOT in the source; it is the scout's suggestion.
- The ordered lower bound 3n-1 is inherited from the unordered Cockayne–Lorimer extremal colouring (red K_{2n-1} + n-1 vertices with all-blue edges), in any vertex placement.
- NOTE: "non-nested matching" is a FAMILY of ordered matchings, not a single ordered graph, so general ordered-Ramsey results (Balko–Cibulka–Král–Kynčl, Conlon–Fox–Lee–Sudakov, Rohatgi, Li 2026) do not apply directly. Dudek–Grytczuk–Ruciński (unavoidable sub-structures / Erdős–Szekeres for ordered matchings) is about unavoidable patterns inside a single matching, not edge 2-colourings of K_m; not relevant to the value.

## CITATION(S)
- [CC25] Onderko (ed.), Open problems of the 33rd Workshop on Cycles and Colourings, arXiv:2511.02892 (v1 only, 4 Nov 2025), Problem 1.1 (J. Barát).
- [BGT] Barát, Gyárfás, Tóth, Monochromatic spanning trees and matchings in ordered complete graphs, JGT 105 (2024) 523–541, arXiv:2210.10135.
- [BFT] Barát, Freschi, Tóth, Matchings avoiding ordered patterns, arXiv:2512.15461 (v2, Dec 2025).
- [dC] P. M. M. de Castro, Minimum blockers and extremal graphs for nonnested matchings, arXiv:2609.14484 (Sep/Oct 2026) — DISPROVES BFT Conjecture 2.6 (the Turán conjecture on which the (2+√3)n bound is conditional).
- [Rényi] Barát, "Ramsey non-nested matching", Rényi Institute open-problem board 2025 (users.renyi.hu/~emlektab/Emlektabla2025_1.pdf), same Problem 1.

## BEST KNOWN BOUNDS / PARTIAL RESULTS
- 3n-1 <= R(n) <= 4n-3 published (BGT: 2n-1 pairwise separated edges give 4n-2; Rcr(2,n)=4n-3 gives a monochromatic CROSSING M_n, hence non-nested, on [4n-3]).
- R(n) <= 4n-6: unpublished, N. Frankl, B. Kovács, L. Ködmön, B. Szabó K., K. Zólomy (personal communication, cited as [12] in BFT).
- (2+√3)n ≈ 3.732n: CONDITIONAL on BFT Conjecture 2.6 (ex_<(n,¬Nest-M_k)=(k-1)n). [dC] constructs counterexamples to Conj 2.6 for every k>=5, n>=2k+1, with excess Θ(k^2) for n>=3k. So Lemma 3.3 of BFT cannot be applied as stated; the conditional route needs an excess bound c·k^2 with small enough c (BFT remark: proven excess C(k-1,2) only yields ≈(2+√5)k, worse than 4k). The CC25 Proposition 1.1 is therefore currently unsupported.
- Exact small values:
  * n=1: 2; n=2: R(2)=5 (BGT Thm 2.9 R*(2,n)=2n+1; also Thm 2.11 with t=2).
  * n=3: R(3)=8 (BGT Thm 2.10 R*(3,n)=2n+2 for n>=3, gives R*(3,3)=8=3·3-1). Published, by hand.
  * Asymmetric: R*(2,l)=2l+1, R*(3,l)=2l+2 (Cockayne–Lorimer form) — published.
  * n=4,5 (possibly 6): "checked" (presumably computer) by the Kovács–Zólomy group; UNPUBLISHED, CC25 says "up to n = 5 or 6" — ambiguous.
  * Partial structural support: BGT Thm 2.6 — if [3n-1] contains a red K_{2n-1} or a blue K_{n-1,2n}, there is a monochromatic non-nested M_n.
  * t-colour, n=2: every t-coloured [t+3] has monochromatic non-nested M_2 (BGT Thm 2.11).
- Related settled analogues (BGT): non-crossing and non-separated versions: R = 3n-1 proved (Thms 2.12, 2.15). Nested/separated: 2(t(n-1)+1); crossing: 2t(n-1)+1.
- No SAT/computational paper on this problem found. Bašić–Damnjanović–Stevanović–Stošić (arXiv:2604.16188, Kissat, small ordered Ramsey numbers incl. NESTED matchings) does not treat non-nested matchings.

## WHAT REMAINS OPEN
- The conjecture R(n)=3n-1 for all n (and any upper bound c·n with c<4 unconditionally, publicly).
- Smallest n with no published value: n=4. Smallest n with no claimed (even unpublished) verification: n=6 or n=7 (CC25 says "5 or 6"). So a public, certified computation for n=4..7 (m=11,14,17,20) would be new as published evidence; n=7 (m=20) would be new beyond any claim.

## QUERIES RUN (2026-11-27)
1. WebSearch: non-nested matching ordered complete graph 2-coloring monochromatic 3n-1 Barát
2. WebSearch: "non-nested matching" Ramsey ordered complete graph 2026
3. WebSearch: monochromatic nonnested matching ordered Ramsey number 3k-1 proof SAT
4. WebSearch: Kovács Zólomy Ködmön Szabó Frankl non-nested matching Ramsey
5. WebSearch: monochromatic plane matching twisted drawing complete graph 2-coloring (alias via twisted drawings)
6. WebSearch: "nonnested" OR "non-nested" matchings ordered graphs Ramsey arXiv 2026 Barát Tóth conjecture 3n-1
7. Semantic Scholar API: citations of arXiv:2210.10135, arXiv:2512.15461, arXiv:2511.02892 (forward citations)
8. arXiv API listing (sorted by date): all:nonnested ; all:"non-nested" ; all:"twisted drawing" ; abs:"ordered complete graph"
9. zbMATH Open API: "non-nested matching" (returned only BFT)
10. Google Scholar: "non-nested matching" monochromatic — BLOCKED (no results returned; not accessible)
11. Full-text greps of PDFs: 2511.02892, 2210.10135, 2512.15461, 2609.14484, 2603.12358 (abstract), 2609.08157, 2606.24863, 2604.16188, 2607.19760, 2502.02155, 2511.04364, Rényi Emlektabla2025_1.pdf

## SOURCES CHECKED
- https://arxiv.org/abs/2511.02892 (PDF) — Problem 1.1 verbatim; bounds 3n-1..4n-2 "trivial"; Kovács/Zólomy improved by ~5, checked n<=5 or 6; Prop 1.1 conditional (2+√3)n. Only v1.
- https://arxiv.org/abs/2210.10135 (BGT, JGT 2024) — definitions; Conj 2.5, 2.8; Thms 2.6, 2.9 (R*(2,n)=2n+1), 2.10 (R*(3,n)=2n+2), 2.11; Rcr gives 4n-3.
- https://arxiv.org/abs/2512.15461 (BFT) — Sec 3.2: 3k-1 <= R <= 4k-6 (upper unpublished [12] Frankl, Kovács, Ködmön, Szabó, Zólomy); Lemma 3.3 conditional on Conj 2.6.
- https://arxiv.org/abs/2609.14484 (de Castro 2026) — counterexamples to BFT Conj 2.6 for k>=5; excess Θ(k^2); exact Turán value open; no Ramsey discussion. Kills the conditional (2+√3)n route as stated.
- https://arxiv.org/abs/2603.12358 — alternating paths ordered Ramsey/Turán; cites BFT; not about non-nested matchings.
- https://arxiv.org/abs/2609.08157 (Li, multicolour ordered matchings) — single fixed matchings; irrelevant.
- https://arxiv.org/abs/2606.24863 — AFL/Kneser hypergraph matchings; irrelevant.
- https://arxiv.org/abs/2604.16188 — SAT small ordered Ramsey numbers incl. nested matchings; no non-nested.
- https://arxiv.org/abs/2607.19760, https://arxiv.org/abs/2502.02155 (Balko survey), https://arxiv.org/abs/2511.04364 — no mention of non-nested matchings / Barát.
- https://users.renyi.hu/~emlektab/Emlektabla2025_1.pdf — Barát's 2025 problem board, same question, open.
- Semantic Scholar forward citations of BGT: BFT, CC25, Dudek–Grytczuk–Ruciński (2 versions), 2303.15610 (crossing-free Hamiltonian cycles), unrelated layout paper — none solves it. Of BFT: de Castro (2 entries), 2603.12358, CC25.
- Google Scholar: not accessible.

## NOTES
- Statement on our list matches the source; crossing pairs ARE allowed. "n=7,8" was not in the source.
- CC25's "trivially 4n-2" is slightly weaker than BGT's own remark (4n-3 via crossing matchings).
- Feasible contribution: SAT certification for n=4..7 (m = 3n-1 = 11,14,17,20), plus checking whether m=3n-2 colourings without the property are only the CL-type. Symmetry breaking: reversal of the order and colour swap. Edge counts: C(20,2)=190 vars for n=7; the number of non-nested 7-matchings on 20 vertices is large (clauses ~ #non-nested M_7 x 2), may need lazy clause generation / CEGAR.
- No AI-assisted claims found.
