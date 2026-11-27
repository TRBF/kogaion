# Lit check: Kourovka 21.130 (Z.-W. Sun), distinct adjacent sums in a cyclic ordering

VERDICT: OPEN (confidence med). Partial results exist: the cases |A| = |G|, |G|-1 and very dense A are known, and there are unrefereed AI-produced results for |A| >= |G|-4 and |A| <= 5.

## CITATION(S)
- Original source: Z.-W. Sun, "Some new problems in additive combinatorics", arXiv:1309.1679 (v9, 2 Mar 2020; Nanjing Univ. J. Math. Biquarterly 36), **Conjecture 3.3(i)**, dated 2013-09-03.
- Kourovka Notebook No. 21, arXiv:1401.0300v50 (2 Nov 2026), Problem **21.130** (new problems, 21st issue, 2026). It has no `*` (solved) mark and no `♯` (AI-solution) mark.
- Z.-W. Sun, "On permutations of {1,...,n} and related topics", arXiv:1811.10503v6 (J. Algebraic Combin.). Its Section 4 reports that Yu-Xuan Ji verified Conj. 3.3(i) by computer for all |G| < 30 (2020).
- R. Beals, J. Gallian, P. Headley, D. Jungreis, "Harmonious groups", J. Combin. Theory Ser. A 56 (1991) 223–238. Odd-order abelian groups are harmonious, which gives the case A = G. The case A = G\{a} also follows.
- R. Müyesser, A. Pokrovskiy, "A random Hall–Paige conjecture", Invent. Math. 240 (2025) 779–867. Theorem 6.9 and Corollary 6.10 give rainbow Hamilton paths and cycles in K_G^+[V; C] for |V|+1 = |C| >= |G| - |G|^{1/2}, for G sufficiently large. The bound is ineffective. This gives the dense case of the conjecture for large G.
- H. Shimizu, GitHub `yygotm/sun-adjacent-sums-deletion` (created 2026-10-11, not refereed, written by AI with GPT/Codex and Claude, with Lean 4 proofs). It claims:
  - the conjecture holds for A = G \ D with |D| = 2, 3, 4 (|G| >= 5, 7, 7), i.e. whenever |A| >= |G| - 4;
  - proofs (not in Lean) for |A| = 3, 4, 5 and for complements of cosets;
  - an exhaustive check of every subset of every odd-order abelian group with |G| <= 35, with no counterexample.

## STATEMENT (exact)
Kourovka 21.130 says: "Let G be a finite additive abelian group with |G| odd. Then any subset A of G with |A| = n > 2 can be written as {a1,...,an} in such a way that all the sums a1+a2, a2+a3, ..., a_{n-1}+a_n, a_n+a1 are distinct."

Sun's Conj. 3.3(i) is the same: n > 2, A an n-subset of a finite additive abelian group with |G| odd, and the cyclic adjacent sums pairwise distinct.
- G is a general finite abelian group, not only a cyclic one.
- The sums are those of adjacent pairs around the cycle, including the wrap-around pair a_n + a_1.
- Sun's companion part (ii), on distinct cyclic differences when n ∤ |G|, is **not** part of 21.130. It is false: A = {0,1,2} in Z_5 is a counterexample (GitHub aliromman/math PR #18, Nov 2026). The reason is that N-2 distinct nonzero differences would have to sum to 0, which is impossible.
- Sun's Remark 3.3 says the conjecture strengthens Snevily's conjecture (Arsovski 2009) in the case A = B. It also notes that the analogue holds in torsion-free abelian groups.

## WHAT REMAINS OPEN
The general case: arbitrary subsets A with 6 <= |A| <= |G| - 5, in all odd-order abelian groups of order > 35. Small groups are covered by computation (|G| < 30 by Ji, |G| <= 35 by Shimizu). Large groups with |A| >= |G| - |G|^{1/2} are covered by Müyesser–Pokrovskiy. No proof exists for sparse A (for example |A| about |G|/2, or |A| = o(|G|)), and neither does a proof for cyclic groups of prime order. I found no Z_p-only result.

## BEST KNOWN BOUNDS / PARTIAL RESULTS
- |A| = 3: trivial, since a_i + a_{i+1} = a_{i+1} + a_{i+2} implies a_i = a_{i+2}.
- |A| = 4, 5: elementary proofs in the Shimizu repo (unrefereed). The case |A| = 4 is easy by hand.
- A = G and A = G\{a}: Beals–Gallian–Headley–Jungreis 1991 (harmonious orderings).
- |A| >= |G| - 4: Shimizu repo (Lean-verified, unrefereed, 2026).
- |A| >= |G| - |G|^{1/2} for G sufficiently large: follows from Müyesser–Pokrovskiy Thm 6.9. The Shimizu repo makes this deduction in its small-sets document, Section 6.
- Computation: all subsets, |G| < 30 (Ji 2020, unpublished, reported by Sun); |G| <= 35 (Shimizu 2026).
- Torsion-free analogue: true (Sun 1309.1679, Remark 1.2/3.3).

## QUERIES RUN (2026-11-27)
WebSearch:
1. "Sun conjecture abelian group odd order subset arranged cycle adjacent sums a_1+a_2 ... a_n+a_1 distinct"
2. "arXiv "a_n+a_1" "pairwise distinct" Sun abelian group odd order arrangement circle"
3. ""Sun" conjecture "distinct adjacent sums" OR "adjacent sums are distinct" cyclic ordering subset abelian group arXiv"
4. ""harmonious" ordering subsets abelian group "pairwise distinct" adjacent sums Müyesser Pokrovskiy partial harmonious"
5. "Kourovka 21.130 Sun conjecture solved"
6. ""Conjecture 3.3" Sun "Some new problems in additive combinatorics" proof adjacent sums cyclic 2025 OR 2026"
7. "cyclic ordering subset Z_p distinct consecutive sums "a_n+a_1" polynomial method Combinatorial Nullstellensatz permanent"
8. "mathoverflow Zhi-Wei Sun arrangement circle sums of adjacent elements distinct abelian group odd order"
9. A "rainbow Hamilton cycle Cayley sum graph" query was not run because the session web-search budget was exhausted.

arXiv listing search (arxiv.org/search):
- "adjacent sums": 4 hits. The only relevant one is 1309.1679. The others are 2610.18431 (a different Sun reciprocal-sum conjecture) and 2607.14887 (polytopes).
- "Sun conjecture abelian group odd order distinct sums ordering": 0 hits.
- ""distinct sums" cyclic ordering abelian": 0 hits.
- The arXiv export API returned empty responses, so it was not usable.

Forward citations:
- Semantic Scholar citations of arXiv:1309.1679 returned 2610.18431, 2610.06289 (Sun's finite-field primitive conjecture, not 3.3), 2609.19114 (Hamiltonicity with primes and primitive elements), 1811.10503, Alon–Bourgain "Additive patterns in multiplicative subgroups", 1405.0799, 1405.0290 and 1402.0984. None solves 3.3(i).
- OpenAlex citers of W1775682007 found 3 old papers, none relevant.
- I did not trace the forward citations of Müyesser–Pokrovskiy myself. Shimizu's repo says it searched them, and those of Beals et al. and Ollis DS10 v3 2025, and found nothing on general subsets.

## SOURCES CHECKED
- arXiv:1309.1679 (PDF v9): exact statement of Conj. 3.3(i)/(ii) and Remark 3.3 (Snevily/Arsovski, torsion-free case).
- arXiv:1401.0300v50 (PDF): 21.130 is verbatim as in statement.md, unmarked (no `*`, no `♯`), and listed under "New Problems (21st issue, 2026)". A web-search summary claimed it was "refuted by Platonov 1976". That is a summarizer error caused by adjacent text; the PDF shows no comment under 21.130.
- arXiv:1811.10503v6: Ji's verification for |G| < 30. Sun's Conjecture 4.10 is a 3-term analogue.
- Müyesser–Pokrovskiy, Invent. Math. 2025 (ORA PDF): Theorem 6.9 and Corollary 6.10 statements read. They cover only near-complete V, C.
- github.com/yygotm/sun-adjacent-sums-deletion (README): deletion results for k = 2, 3, 4, small sets, computation to |G| <= 35. It explicitly says "The conjecture for arbitrary subsets remains open" and that it was written by AI.
- github.com/aliromman/math PR #18: disproves Conj. 3.3(ii) (differences), not 3.3(i).
- arXiv:2610.40712 (Nguyen–Tran–Vu, Alspach–Liversidge / Graham rearrangement in abelian groups): the full text was grepped. There is no mention of adjacent sums or Sun, and it addresses partial sums only.
- arXiv:1809.02684 (Hicks–Ollis–Schmitt, polynomial method for distinct partial sums in Z_p): deals with partial sums, not cyclic adjacent sums.
- arXiv:2610.06289: Sun's finite-field primitive circular-permutation conjecture, a different problem.
- Not accessed: Google Scholar, zbMATH, and MathOverflow directly (search budget). No MathOverflow thread by Sun on this surfaced in the web results.

## NOTES
- **Reformulation.** In an odd-order group, x + y = x + z implies y = z. So colouring the edge ab of K_A by a + b gives a proper edge-colouring in which every colour class is a matching. The conjecture asks for a **rainbow Hamilton cycle** in this "sum-colouring" of K_A. General properly coloured K_n need not have rainbow Hamilton cycles (Maamoun–Meyniel), so the group structure is essential. This is exactly the Müyesser–Pokrovskiy framework (K_G^+), but their method needs near-complete A.
- **Gap.** The sparse or medium-density regime is completely open, even for G = Z_p. A natural target is to look for a Combinatorial Nullstellensatz or permanent argument for Z_p with small n, like Hicks–Ollis–Schmitt for partial sums. The relevant polynomial is prod_{i<j, cyclic non-adjacent}(x_i + x_{i+1} - x_j - x_{j+1}) prod_{i<j}(x_j - x_i). Odd order is needed: in Z_2^k, or with elements of order 2, it can fail.
- **AI activity.** The Shimizu repo (Oct 2026, GPT/Codex + Claude, Lean-verified) shows other people are actively working on this problem with AI. The Kourovka notebook has not yet marked it. A future `♯` is plausible if someone claims a full solution.
- Counterexample search: exhaustive search already covers |G| <= 35 with no counterexample, so the chance of a small counterexample is low.
