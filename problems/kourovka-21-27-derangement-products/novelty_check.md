# Novelty re-check: Kourovka 21.27 (products of two derangements), as of 2026-11-30

VERDICT: PARTIALLY KNOWN. Kourovka 21.27 as a whole is still OPEN (confidence high: forward citations traced). The computations are partly new and partly already covered:
- **New:** the BF Remark 3.17 cases L_n(q) with H = P1 or P_{n-1} (n=4: q=2,3,4,5,9; n=5: q=2,3; n=6,7,8: q=2), plus every action with insoluble H and delta <= 1/2 of the non-linear groups.
- **Already known:** soluble H, all L_n actions other than P1/P_{n-1}, and every action with delta > 1/2 (these follow from a one-line lemma).
- **ClassicalMaximals bug:** already found and fixed upstream (PR #181, merged 2026-11-14; released in v1.2 on 2026-11-27). It is NOT a new finding.

## CITATION(S)
- [LST] M. Larsen, A. Shalev, P. H. Tiep, Products of derangements in simple permutation groups, Forum Math. Sigma 10 (2022) e83; arXiv:2003.12882v2. Theorem A: |G| sufficiently large, not effective. Theorem B: A_n. Theorem 2.4: L_n(q) with H <= P1, for n >= 33 or (n >= 7 and q > 7^481). The paper's only GAP computations concern alternating groups.
- [BF] T. C. Burness, M. Fusari, On derangements in simple permutation groups, Forum Math. Sigma 13 (2025) e98, 62 pp.; arXiv:2409.01043v2 (1 Jun 2025, the latest version). Source read in full: bf_derangements_revised.tex, plus the Bristol "final" PDF.
  - Numbering in the published version: LST conjecture = Conjecture 8 (intro) = Conjecture 3.1; strong form "G = {1} ∪ CD except (L2(7), S4)" = Conjecture 11. Our compute/report.md calls the strong form "Conjecture 7", and lit_check.md calls the LST conjecture "Conjecture 5". Neither matches; use 8 / 11 / 3.1.
- **BF Remark 3.17, verbatim from the arXiv v2 source:**
  > "Suppose $n \geqs 4$ and $H$ is contained in a $P_1$ or $P_{n-1}$ parabolic subgroup. If $n \geqs 33$, then the two classes $C,D$ in [LST, Theorem 2.4(i)] are derangements and we have $G = \{1\} \cup CD$. And the same conclusion holds if $n \geqs 7$ and $q> 7^{481}$ by [LST, Theorem 2.4(ii)]. So the open cases here are when $4 \leqs n \leqs 6$ (for all $q$ at most some unspecified constant) and when $7 \leqs n \leqs 32$ with $q \leqs 7^{481}$."
  - **CORRECTION to lit_check.md:** the bound is q <= 7^481 (7 to the power 481), not "q <= 7481". pdftotext flattens the superscript. All of our L_n P1 cases lie inside the stated open range either way.

## Exactly what BF already verified (rank >= 2 Lie type), from the source
1. **Theorem 3.16(i), L3(q), q >= 3:** proved theoretically (G = {1} ∪ C^2) for all actions.
2. **Theorem 3.16(ii), L_n(q), n >= 4, H not <= P1, P_{n-1}:** proved for all n and q. Computational parts:
   - L6(2) and L7(2), all maximal H other than P1/P_{n-1}, checked in Magma (G = C^2 for a single derangement class).
   - L_n(2) with H = Sp_n(2), 8 <= n <= 28, checked in Magma (delta > 1/2).
   So every non-P1/P_{n-1} action of our L4(3), L5(2), L6(2), L7(2), L8(2), L4(4), L4(5), L4(9), L5(3) is KNOWN.
3. **Theorem 4.1(ii)/D(ii), soluble H, all simple groups:**
   - Table "parab1" (Magma): L4(3) P2, P_{1,3}; L5(2) P_{2,3}; L5(3) P_{2,3}; L6(2) P_{2,4}; L6(3) P_{2,4}; U4(2) P1; U4(3) P1; U5(2) P1; Sp6(2) P2; PSp6(3) P2; Omega7(3) P2; O8+(2) P2, P_{1,3,4}; O8+(3) P2, P_{1,3,4}.
   - Table "nparab" (Magma): soluble non-parabolic H in L3(2), L3(3), L3(4), L4(3), L6(3), L8(3), U4(2), U4(3), U5(2), U6(2), U6(3), U8(3), U9(2), U12(2), PSp6(3), PSp8(3), Omega7(3), O8+(2), O8+(3), O12+(3), O16+(3).
   - Lemma "ex_small" (Magma): soluble H in G2(2)', 2G2(3)', G2(3), 2F4(2)', 3D4(2), 3D4(3).
   - Everything else with soluble H is done theoretically.
4. **Lemma 3.22 (easy2):** delta(G) > 1/2 implies G = Delta(G)^2. Any of our actions with delta > 1/2 is therefore an immediate corollary of a known lemma. BF did not list these cases, but they are not mathematically new.
5. BF did no systematic sweep of insoluble-H actions of rank >= 2 groups outside L_n. For U_n, PSp, POmega and the exceptional groups with insoluble H, BF prove nothing (only the soluble-H theorem).

### Which of our cases are genuinely new
- **New and substantive (the BF Remark 3.17 open cases):** L_n(q), H = P1 or P_{n-1}, for (n,q) = (4,3), (4,4), (4,5), (4,9), (5,2), (5,3), (6,2), (7,2), (8,2). Per BF's own text, all are open.
- **New, insoluble H with delta <= 1/2 (not covered by any BF theorem):** the 74 phase-1 pairs in compute/tables_phase1_not_covered_by_BF.md cover these groups:
  - U4(2), S4(4), S6(2), U4(3), G2(3), S4(5), U5(2), 2F4(2)', O8+(2), O8-(2), 3D4(2), G2(4), O7(3), S6(3), G2(5), U6(2), S8(2), F4(2);
  - plus L4(3), L5(2), L6(2), L7(2) via P1/P_{n-1} only.
  I spot-checked the classifier (newcases.py) against BF Tables parab1/nparab. The soluble P1s of U4(2), U4(3), U5(2), and P2 of S6(2), S6(3), are correctly excluded.
- **Phase-3 groups:** the actions with delta <= 1/2 and insoluble H are the new ones:
  - S4(7) ×2, S4(8) ×4, S4(9) ×2;
  - U4(4), U4(5), U5(3) ×2, U5(4) ×2, U7(2) ×2;
  - S6(4) ×3, S6(5) ×2, S8(3) ×2, S10(2) (P1, Sp2×Sp8, O10±);
  - O7(5) ×2, O9(3) ×3, O8-(3) ×2, O10+(2) ×4, O10-(2) ×2, O12-(2) ×2;
  - for L4(4), L4(5), L4(9), L5(3), L8(2), only P1/P_{n-1}.
  (Counts come from compute/tables_phase3_maxes.md and are not re-verified for solubility.)
- **No new substantive content:** O8+(3). The exact phase-1 ctbllib data give delta ~ 0.5003 > 1/2 for the six O7(3)-type classes (index 1080), and no O8+(3) pair appears in the not-covered table. The phase-3 delta ~ 0.437 / 0.414 figures for O8+(3) are only CONSERVATIVE lower bounds (see out/c9b.txt), not true values. So for O8+(3), G = Delta^2 follows from BF Lemma 3.22 and soluble-H results. Do NOT list O8+(3) as a new case. (compute/tables_phase3_maxes.md presents conservative bounds in the delta column, which is misleading. Label them.)
- **Not new, by isomorphism:** S6(2) = O7(2), U4(2) = PSp4(3); none of our groups is alternating or sporadic.

## Problems found in our own claim while checking
- **S10(2) is incomplete:** compute/tables_phase3_groups.md says "10/12" maximal classes, but report.md lists S10(2) among the groups with "all maximal subgroups". The rows are M1–M8 from ClassicalMaximals plus M1x, M2x (the O10±(2) C8 subgroups). Two maximal classes are missing, plausibly from C2 (Sp2(2) wr S5 or GL5(2).2) and/or C3 GU5(2).2 (not verified which). Our claim must not include S10(2) as "every transitive action" until those two classes are done.
- O12+(2) is partial (4/20), as already stated.
- **ClassicalMaximals v1.2 (2026-11-27) fixes further bugs** that touch phase-3 inputs:
  - #187/#197: for q odd, some types of Omega±(n,q) were listed twice while their other Omega-class was missing (examples: Omega-(6,3), Omega+(10,3)). This affects O8-(3) potentially.
  - The missing class is the image of a listed class under an outer (conformal) automorphism. G = Delta^2 is Aut-invariant, so the verdicts should be unaffected.
  - However, a "#classes done/total" count matching the expected number is then NOT evidence of completeness. Recommend re-running O8-(3) (and ideally all phase-3 groups) under ClassicalMaximals 1.2.
  - Other 1.2 fixes do not concern our cases: #182 (SU parabolics, q = 8, 16), #183 (C5 GU(n,q0), needs an odd-degree subfield), #198/#199 (Sp-type C5 in SU, q ≡ 3 mod 4: U4(3) is cross-checked against ctbllib anyway), #180 (Sp12(4), Sp12(8)), #184/#189 (Omega+(8,9), Omega-(6,11)).

## WHAT REMAINS OPEN
- The full conjecture: G = Delta(G)^2 for every finite simple transitive G.
- Concretely open per BF/LST:
  - L_n(q) with H <= P1 or P_{n-1}, for 4 <= n <= 6 and q below an ineffective constant, and for 7 <= n <= 32 with q <= 7^481 (minus our computed cases);
  - all U_n(q) (n >= 4), PSp_{2m}(q) (m >= 2), POmega^±_n(q), and exceptional groups (rank >= 2) with insoluble point stabiliser, below LST's ineffective size bound.
- No finite computation finishes the problem, because LST's bound is ineffective.

## BEST KNOWN BOUNDS/PARTIAL RESULTS
- LST: |G| sufficiently large; A_n.
- Shalev's 8ECM survey: Lie type of bounded rank, |G| >> 0.
- BF: sporadic, rank one, and A_n (strong form); soluble H; L3(q); L_n(q) with H not <= P1, P_{n-1}; L_n(q) with H <= P1 for n >= 33 or (n >= 7, q > 7^481); delta > 1/2 suffices.
- Kishnani–Kundu, arXiv:2608.22428: refinements for S_n and A_n only.

## QUERIES RUN (all 2026-11-30)
- Fetched the arXiv source 2409.01043v2 (BF) and grepped it for Magma/GAP/computation/Remark/Conjecture/Table. Read sections 3.4 and 4.3–4.4 in full.
- Fetched the Bristol final PDF (seis.bristol.ac.uk/~tb13602/docs/bf_derangements_final.pdf) and grepped Remark 3.17 and the conjecture numbering.
- arXiv API: id_list=2409.01043 (latest is v2, 1 Jun 2025); id_list=2003.12882 (v2); id_list=1401.0300 (latest is v50, 2 Nov 2026).
- Fetched the arXiv source 2003.12882 (LST) and grepped for GAP/Magma/computation.
- WebSearch (Google-type):
  - "\"product of two derangements\" simple group"
  - "Burness Fusari \"derangements\" simple permutation groups conjecture Larsen Shalev Tiep 2026"
  - "\"derangement width\" groups of Lie type arXiv"
  - "every element product of two derangements finite simple group Lie type rank two conjecture proved"
  - "mathoverflow derangements product simple transitive group Larsen Shalev Tiep"
  - "Kourovka 21.27 derangements AI solved OR computation \"21.27\""
  - "\"21.27\" Kourovka derangements"
  - "Larsen Shalev Tiep derangements conjecture small groups computation GAP 2026 arXiv ..."
  - "zenodo Kourovka \"21.27\" OR \"derangements\" Jayadevan OR Nilradical preprint 2026"
  - "whataifound Kourovka derangements product"
  - "Marco Fusari PhD thesis derangements simple groups width"
- OpenAlex forward citations: filter=cites:W4296833403 (LST FMS) gave 2 results; filter=cites:W4411567224 (BF FMS) gave 6. Also OpenAlex works of Fusari (A5079141800).
- Semantic Scholar citations API: arXiv:2409.01043 (5 citers), arXiv:2003.12882 (5), DOI 10.1017/fms.2022.69 (1).
- arXiv full search, sorted newest: "derangements" (top 50), "derangement width" (0 hits), "products of derangements". Titles were resolved via the API.
- arXiv API author queries: au:Burness (15 most recent, latest 2026-11-11), au:Fusari.
- zbMATH Open API: ti:derangements py:2025-2026.
- StackExchange API (MathOverflow): "derangements simple"; "product of two derangements".
- GitHub (gh api) gap-packages/ClassicalMaximals: releases; all issues/PRs; #181, #182, #186, #187, #191, #192, #197, #203, #204; CHANGES.md.
- Kourovka: v50 LaTeX source grep; kourovkanotebookorg.wordpress.com front page; December 2026 update PDFs (wp-content/uploads/2026/11/21tkt-1.pdf and 21upd-1.pdf), grepped.
- Shalev 8ECM chapter (EMS Press, doi 10.4171/8ECM/21): pdftotext, derangement section.
- arXiv abs/html of 2607.17477, 2608.29219, 2611.13792, 2611.21894 (Harper survey), and the whataifound.org Kourovka page.

## SOURCES CHECKED
- arXiv 2409.01043v2 source / FMS 13 e98 (BF):
  - Remark 3.17 quoted above.
  - Computational coverage for rank >= 2 is exactly as listed above: L6(2), L7(2) non-P1; L_n(2) on Sp_n(2) cosets; soluble-H tables; small exceptional groups with soluble H.
  - Conjecture 8 / 11 are stated as open.
- Bristol final PDF: same Remark 3.17 text. "q > 7481" in the text extraction is 7^481.
- arXiv 2003.12882 (LST): GAP used only for alternating groups. Thm 2.4 is the source of the n >= 33 / q > 7^481 thresholds.
- EMS 8ECM chapter (Shalev 2023): Thm 2.4 there gives alternating or bounded-rank Lie type with |G| >> 0. Ineffective; nothing new.
- OpenAlex / Semantic Scholar citers:
  - of LST: BF, LST-TAMS, 2305.04806, 2109.03922, 2006.07703, 2004.01950, 2003.14270. None of these addresses the conjecture for Lie type beyond the above.
  - of BF: 2601.20500 (Kronecker classes), 2607.03307 (Burness–Wang, regularity), 2608.22428 (Kishnani–Kundu, S_n/A_n), 2502.09498 (origamis), 2610.35537 (Lie algebras 2-generation), 2611.21894 (Harper survey; explicitly omits width questions). None settles new cases.
- arXiv newest-first search for "derangements" (through 2611.31657): no paper on derangement width or products for Lie type.
- Burness's recent arXiv papers (to 2026-11-11): none on derangement products.
- zbMATH 2025–26 "derangements" titles: none relevant beyond BF and KK.
- MathOverflow (StackExchange API): no thread on this question.
- Kourovka v50 (2 Nov 2026) and the December 2026 update (posted 30 Nov 2026, 21tkt-1.pdf): 21.27 carries no * and no ♯ mark. 21upd-1.pdf does not mention 21.27.
  - A WebSearch summary claimed "No, not for every (AI solution confirmed by I. B. Gorshkov)" for 21.27. That is FALSE: the note belongs to Problem 21.53 (Gorshkov, solved by "Nilradical"), as verified in the LaTeX source.
  - 21.27 is new in the 21st edition, so it cannot be in the Archive of Solved Problems.
- arXiv 2607.17477, 2608.29219, 2611.13792 (AI-assisted Kourovka solution papers) and whataifound.org (problems 3.46, 18.50, 19.25, 20.125, 21.8, 21.24, 21.147, 21.150): none addresses 21.27; no derangement content.
- ClassicalMaximals GitHub:
  - PR #181 "Add missing C1 subgroups of Omega-(n, q)" by fingolfin, opened 2026-11-13, merged 2026-11-14. Its body: "for even i < n/2 ... passed epsilon_0 = 1 both times ... Omega-(8, 2), for example, lacked its class of order 120960." This is exactly our bug.
  - CHANGES.md 1.2 (2026-11-27) lists it. Release v1.2 is tagged 2026-11-27.
- Not accessible: Google Scholar (HTTP 302 redirect / blocked; not used). The Kourovka WordPress site rate-limited once (HTTP 429), then succeeded.

## NOTES
- The reduction to maximal H is valid (Delta_K ⊆ Delta_H for H <= K), so "every transitive action" equals "every maximal H". P1 and P_{n-1} are swapped by the inverse-transpose automorphism, so they give the same verdict.
- **Framing for any write-up:**
  - The substantive new items are (a) the nine L_n(q) P1 cases from BF's explicit open list, where we also show the strong form G = {1} ∪ C^2 with a single class; and (b) the insoluble-H, delta <= 1/2 actions of U/S/O/exceptional groups.
  - Actions with delta > 1/2 are corollaries of BF Lemma 3.22. Soluble-H and non-P1 L_n actions are BF theorems.
  - The "bug found" must be reworded as "independently encountered a bug already fixed upstream in ClassicalMaximals 1.2 (PR #181)".
- A possible "known corollary" risk was not found in the literature: Thompson-type results G = C^2 with C a class of elements with no eigenvalue in F_q (for example Singer-type classes) for L_n(q), small q. BF, who are experts, list these cases as open, which is strong evidence that no such corollary is known.
- Search budget was adequate this time. Forward citations were traced through two independent indices (OpenAlex, Semantic Scholar). Both may lag by a few weeks for November 2026 preprints.
