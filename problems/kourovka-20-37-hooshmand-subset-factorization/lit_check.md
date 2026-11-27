# Lit check: Kourovka 20.37 (Hooshmand, 2-fold subset factorization)

VERDICT: OPEN (confidence high). Reduced to non-abelian simple groups; proved for all finite groups whose non-abelian composition factors have order <= 10 000; no counterexample known.

CITATION(S):
- R. R. Bildanov, V. A. Goryachenko, A. V. Vasil'ev, "Factoring nonabelian finite groups into two subsets", Sib. Elektron. Mat. Izv. 17 (2020) 683-689, arXiv:2005.12003, Zbl 1437.20018, MR4206494.
- M. H. Hooshmand, "Basic results on an unsolved problem about factorization of finite groups", Comm. Algebra 49(7) (2021) 2927-2933. Abstract: positive answer for all supersolvable groups (this paper is about the k-fold 19.35, with k=2 as a special case).
- Kourovka Notebook No. 21, arXiv:1401.0300v50 (2 Nov 2026): 20.37 is listed without the * (solved) mark and without the ♯ (unverified AI) mark. The only comment is the 2025 one quoted in statement.md.

WHAT IS SETTLED (k = 2):
1. Reduction (BGV Prop. 1 / Lemma 2.1, also Hooshmand 2021): if N is normal in G and both N and G/N are in F, then G is in F. So a minimal counterexample is non-abelian simple.
2. BGV Lemma 2.2 / Prop. 1(ii): if H < G and H is in F, then no divisor a with a | |H| or (|G|/a) | |H| can fail. So a minimal counterexample has no prime-index subgroup, and its bad divisors a must satisfy: neither a nor |G|/a divides the order of any maximal subgroup.
3. BGV Prop. 2, also Bergman arXiv:2608.08928 Thm 1.1 (Bergman declined to publish because it is essentially BGV Prop. 2): if a is a product of a sub-multiset of the indices in some subgroup chain, then (a, |G|/a) is realizable. This covers all solvable groups, supersolvable groups (Hooshmand), and CLT groups.
4. BGV Theorem 3: every finite group whose non-abelian composition factors have order <= 10 000 is in F. That means all simple groups up to L2(27), order 9828. They used GAP plus a double-coset/exact-cover trick: A = H*A0, B = B0*K with H and K of coprime orders. The nontrivial cases were L2(8) (a = 12, 21), L2(13), L2(17), L2(19), L2(23), L2(25), L2(27). Note: A7 (order 2520) is missing from their Table 1. It is trivially covered because A6 < A7 has prime index 7 and A6 is in F. The table is therefore 15 rows, not 16, but the theorem is still correct.
5. Kabenyuk arXiv:2401.09306: L2(7) and A6 are k-factorizable for every k (multifold), which includes k = 2. Nothing new beyond order 10 000.
6. BGV went partway on M12 (order 95 040): after Prop. 1, the remaining a are {135, 270, 297}. They verified 135 and 297. a = 270 (b = 352) was left OPEN in print, and I found no later resolution.

WHAT REMAINS OPEN: everything for non-abelian simple groups of order > 10 000. No paper extends the bound past 10 000. Kabenyuk arXiv:2102.08605v6 (23 Oct 2026), Kabenyuk arXiv:2512.22900, McCulloch arXiv:2607.20569v3 (Aug 2026), Bergman arXiv:2608.08928v2 (Sep 2026) and Hooshmand-Kabenyuk arXiv:2610.39463 (29 Oct 2026) all still describe k = 2 as open with the bound at 10 000.

SMALLEST UNSETTLED CASE (my computation using the BGV Prop. 1(ii) filter and ATLAS maximal-subgroup orders; script at /tmp/k2037/cand.py. As a sanity check it reproduces BGV's M12 list {135, 270, 297}):
- The smallest simple group not covered in the literature is L2(29) = PSL(2,29), order 12180 = 2^2*3*5*7*29. Its maximal subgroups have orders 406 (29:14), 60 (A5), 30 (D30) and 28 (D28). After the subgroup-divisibility filter, the remaining a <= sqrt(n) are {21, 35, 42, 70, 84, 87, 105}, each paired with b = 12180/a.
- The next groups and their remaining a:
  - L2(31), order 14880: {40, 48, 62, 80, 120}
  - L2(37), order 25308: {57, 148}
  - U4(2), order 25920: none, so it is settled by Prop. 1(ii) alone (implicitly, never stated in print)
  - Sz(8), order 29120: {35, 40, 70, 80, 91, 104, 140, 160}
  - L2(32), order 32736: {12, 24, 44, 48, 88, 93, 96, 176}
  - L2(41): {24, 28, 35, 56, 70, 105, 120, 123, 140}
  - L2(43): {28, 33, 66, 77, 84, 86, 154, 172}
  - L2(47): {69, 92, 94, 138, 141, 184, 188}
  - L2(49): {35, 40, 70, 75, 80, 105, 120, 140, 210, 240}
  - U3(4): {26, 52, 78, 104, 156, 200}
  - L2(53): {36, 39, 78, 117, 156, 159, 212, 234}
  - M12: {135, 270, 297}, of which 135 and 297 are done by BGV
- Caveat: these are "not covered in print", not "hard". BGV's coprime double-coset trick will very likely dispose of L2(29) quickly. For a = 21, for example, take H = C7 and K = 29:2 inside the Borel subgroup. Treat the "J1 / 175 560" bound some search snippets mention as UNSUPPORTED: neither the arXiv version nor the published SEMR PDF says it.

BEST KNOWN BOUNDS/PARTIAL RESULTS: All groups with non-abelian composition factors of order <= 10 000 are covered, as are all solvable groups and all groups with a prime-index chain. M12 is partially done (only a = 270 remains). For k >= 3 the answer is negative: A4 with (2,3,2) (Bergman 2020), counterexamples for all k >= 3 (Kabenyuk, McCulloch), and simple-group obstructions of type (2, |G|/4, 2) for PSL(2,q), Ree groups and J1 (Kabenyuk 2102.08605 Rem. 3.7). That is archived 19.35, not 20.37.

QUERIES RUN (all 2026-11-27):
1. WebSearch: Hooshmand factorization finite group subsets |A|=a |B|=b G=AB
2. WebSearch: Bildanov Goryachenko Vasil'ev factoring nonabelian finite groups into two subsets
3. WebSearch: arXiv "Hooshmand" problem factorization of finite simple groups into subsets of given sizes 2024 OR 2025 OR 2026
4. WebSearch: "factoring nonabelian finite groups into two subsets" 175560 OR "J_1" OR "Janko"
5. WebSearch: Hooshmand "Basic results on an unsolved problem about factorization of finite groups" abstract
6. WebSearch: "2-factorizable" simple groups Vasil'ev OR Kabenyuk OR Goryachenko 2023 2024 2025 subsets
7. WebSearch: semr.math.nsc.ru Bildanov Goryachenko Vasil'ev 2020 17 683 factorization two subsets
8. WebSearch: mathoverflow "factorization of a finite group by two subsets"
9. WebSearch: Kourovka 20.37 solved AI OR GPT OR Gemini OR Claude factorization subsets finite group 2026
10. WebSearch: "M_{12}" OR "M12" factorization into two subsets 270 352 "2-factorizable" OR "exact cover" simple group
11. WebSearch: "CFS property" OR "converse of factorization by subsets" finite simple group 2026
12. WebSearch: github OR zenodo "Kourovka" "20.37" factorization subsets counterexample OR proof
13. Semantic Scholar API: forward citations of DOI 10.1080/00927872.2021.1884254 (Hooshmand 2021), which gave 12 citing papers. The arXiv:2005.12003 citations query returned empty, and a retry was rate-limited (HTTP 429).
14. zbMATH Open API: document search for the BGV title (Zbl 1437.20018; the review text is unavailable because of licensing).
15. StackExchange API: MathOverflow question 177747 and its answers.
16. Full-text grep of the Kourovka v50 PDF for 20.37 and 19.35, and for the ♯ markers.

SOURCES CHECKED:
- arXiv:1401.0300v50 (Kourovka, 2 Nov 2026): 20.37 is unmarked (no * and no ♯). The archived 19.35 is answered "No" (A4 (2,3,2); McCulloch for all k >= 3).
- arXiv:2005.12003 plus the published PDF semr.math.nsc.ru/v17/p683-689.pdf plus old.math.nsc.ru/~vasand/Papers_eng/GroupTilings5.pdf: the bound is 10 000, and M12 a = 270 is left open. No 175 560 claim appears anywhere.
- Hooshmand, Comm. Algebra 49 (2021) (abstract only, via tandfonline and search; full text not accessed): proves the supersolvable case.
- arXiv:2102.08605v6 (Kabenyuk, 23 Oct 2026): "All finite simple groups of order at most 10000 are 2-factorizable". k >= 3 counterexamples. Rem. 3.7 on simple groups (k >= 3 only).
- arXiv:2401.09306 (Kabenyuk 2024): orders 168 and 360 are multifold-factorizable.
- arXiv:2512.22900 (Kabenyuk, Lagrange subsets): restates the 10 000 status. The strong CFS classification is a different, stronger property.
- arXiv:2504.11503 (Hooshmand-Kohl, IJGT 2026): "CFS property" equals 20.37; partial solutions are only [BGV, Hooshmand].
- arXiv:2604.08724 (Hooshmand 2026): calls 19.35/20.37 "only partially answered".
- arXiv:2607.20569v3 (McCulloch, Aug 2026): says explicitly that "k = 2 ... is still open, see Question 20.37".
- arXiv:2608.08928v2 (Bergman, Sep 2026): "not known whether there are any such counterexamples with k = 2 [Question 20.37]". The chain-sufficient condition is essentially BGV Prop. 2.
- arXiv:2610.39463 (Hooshmand-Kabenyuk, 29 Oct 2026): calls it "a challenging open question".
- arXiv:2607.17477 (Aristotle/Harmonic, AI-solved Kourovka problems): 20.37 is not among them.
- arXiv:2608.29219 (Ionin-Semidetnov, LLM-assisted Kourovka solutions): 20.37 is not among them.
- arXiv:2311.07061 (complete factorizations): not relevant to 20.37.
- arXiv:2103.08353: withdrawn and superseded by 2102.08605.
- MathOverflow 177747 (Hooshmand 2014; answer by Peter Mueller): L2(8) with (21,24) solved via A = G7*G3 plus exact cover. No counterexample. MathOverflow 316262 was not fetched.
- GitHub/Zenodo search: no 20.37 claims found.
- Not accessed: Google Scholar (no direct access), the ResearchGate page (403), and the kourovka-notebook.org live updates page. The v50 arXiv version dated 2 Nov 2026 is used instead.

NOTES:
- In 20.37 a and b are ordered, but by inversion (AB = G implies B^-1 A^-1 = G), a fails exactly when b fails, so it suffices to check a <= sqrt(n).
- Trivial a = 1 and a = n are allowed and trivially fine.
- Normalized factorizations (1 in A and in B) can be assumed (Bergman Lemma 2).
- Tractability: a general proof needs CFSG plus case analysis. That is out of reach without a new structural idea, because PSL(2,q) has few maximal subgroups, so many divisors fail the subgroup filter. The realistic contributions are computational:
  (a) settle M12 with a = 270 (the one case explicitly left open in print);
  (b) extend the 10 000 bound, e.g. to all simple groups of order < 10^5 or < 10^6, using BGV's coprime double-coset method plus an exact-cover/SAT solver.
- For PSL(2,q) a uniform construction (e.g. using the Borel subgroup q:(q-1)/2 together with dihedral subgroups) might be provable. That would be a genuine new partial result. No paper attempts it.
