# Novelty re-check: Kourovka 20.37 (Hooshmand), computational extension past 10 000

Mode: novelty re-check (step 5). Date: 2026-11-30.

VERDICT: OPEN (confidence high) for 20.37 itself. Our claimed result is NEW, with one qualification. A8 and U4(2) follow from existing theory (BGV Prop. 1(ii)) with no computation, although nobody has stated this in print. Every other group and (a,b) pair in our claim is covered neither by prior literature nor by any existing general theorem. The only prior attempt is a withdrawn and invalid preprint, Gasimli arXiv:2006.06396, which claimed M12 (a = 270) and L3(4) (a = 35, 70, 140). Details are below.

CITATION(S):
- Bildanov, Goryachenko, Vasil'ev (BGV), Sib. Elektron. Mat. Izv. 17 (2020) 683-689, arXiv:2005.12003, Zbl 1437.20018. Proves Theorem 3 with the bound 10 000. M12 a = 270 is left open in print.
- Hooshmand, Comm. Algebra 49(7) (2021) 2927-2933, Zbl 1534.20044. Full text not accessed (HTTP 403). By its abstract and citing papers, the k = 2 results are: solvable groups, supersolvable groups (multifold), and groups in which every divisor d of |G| has a subgroup of order d or of index d ("weakly CLT").
- Bergman, arXiv:2608.08928v2 (6 Sep 2026), Thm 1.1 (chain sub-multiset criterion). Bergman himself says it is essentially BGV Prop. 2.
- McCulloch, arXiv:2607.20569v3. Its k = 2 case is Bergman's theorem.
- Kabenyuk, arXiv:2102.08605v6 (23 Oct 2026), Lemma 5.6. This is the double-coset (a, s, b) lemma, the same mechanism as the BGV coprime trick.
- Gasimli, "Factorization of finite simple groups", arXiv:2006.06396. v1 is dated 6 Jun 2020. It was WITHDRAWN in v2 (15 Jun 2020) "due to errors in the proof strategy and Lemma 3.6".
- Kourovka Notebook: arXiv:1401.0300v50 (2 Nov 2026), and the December 2026 update posted 30 Nov 2026 (kourovkanotebookorg.wordpress.com, files 2026/11/21tkt-1.pdf and 2026/11/21upd-1.pdf).
- MathOverflow 518284, M. H. Hooshmand, posted 2026-11-28. It describes 20.37 (the CFS conjecture) as "the central open case", known for groups of order <= 10000. It asks as an open question: "Is k0(PSL(2,q)) >= 2 for all q >= 13 (Hooshmand's Question V)?"

ANSWERS TO THE THREE QUESTIONS

1. Has anyone extended BGV past 10 000? NO, with one exception that does not count.
   - No published or arXiv work, through 30 Nov 2026, proves 2-factorizability for any nonabelian simple group of order > 10 000.
   - The forward citations of BGV (Semantic Scholar, 13 papers) and of Hooshmand 2021 (12 papers) were all checked. Every 2025-2026 paper still quotes the bound as 10 000: Kabenyuk 2102.08605v6, 2512.22900; McCulloch 2607.20569v3; Bergman 2608.08928v2; Hooshmand-Kohl 2504.11503; Hooshmand-Kabenyuk 2610.39463; and Hooshmand's own MO post of 2026-11-28.
   - No paper settles PSL(2,q) for all q. Hooshmand still poses this as an open question on MO (2026-11-28).
   - No paper settles Sz(8).
   - The only exception is Gasimli arXiv:2006.06396v1, now withdrawn. It claimed that all Mathieu groups and "some linear and unitary groups" are 2-factorizable. That includes M12 a = 270 (Lemma 3.6: "M12 = PSL2(11)·Z2·M9 ... switch ...") and L3(4) a = 35, 70, 140 (Lemma 3.7, using a claimed Sylow factorization P7P3P2P5).
     - The argument rests on a false "switch" rule: G = BC with B or C a subgroup implies G = CB. This fails because a right transversal need not be a left transversal.
     - The author withdrew the paper for "errors in the proof strategy and Lemma 3.6". No later paper cites it as a result, and BGV-citing papers still list M12 a = 270 as open.
     - So it is not prior art for L3(4) or M12. It should still be mentioned in any write-up, since it is the only earlier claim on these groups.

2. Does a general theorem make our groups trivial? Only for A8 and U4(2).
   The existing general tools are:
   - (i) BGV Lemma 2.1, the normal-subgroup reduction. It does not apply to simple groups.
   - (ii) BGV Lemma 2.2 / Prop. 1(ii), the subgroup-divisor filter (Hooshmand's "subgroup of order d or index d" is a special case).
   - (iii) BGV Prop. 2 and Bergman Thm 1.1, the chain sub-multiset criterion.
   - (iv) Hooshmand's solvable and supersolvable results. They do not apply here.
   - (v) Kabenyuk Lemma 5.6 and the BGV double-coset trick. These are a search method, not a theorem covering specific a.

   KEY OBSERVATION (proved here, easy): for a group whose proper subgroups all lie in F, Bergman's chain criterion (iii) covers nothing beyond the filter (ii). Look at the top step G_{n-1} < G of the chain. If its index is assigned to a2, then a1 is a product of indices inside G_{n-1}, so a1 divides |G_{n-1}|. Otherwise a2 divides |G_{n-1}|. Either way the pair is already covered by (ii). The same argument works for chains whose bottom term is any F-subgroup. By BGV Thm 3 every proper subgroup of each of our groups lies in F, so the remaining lists computed with the Prop. 1(ii) filter are exactly the cases not covered by existing theory.

   Minimal logarithmic signature (MLS) constructions (e.g. for PSL(2,q) and the Suzuki groups) give exact multi-factorizations. Merging their blocks gives only prefix products. For the cases I checked by hand (L2(29) a = 21, and Sz(8) a = 35 from the Borel × (q^2+1)-transversal structure), such prefixes do not hit the remaining a. I did NOT check every MLS paper exhaustively, so this point has medium confidence.

   Breakdown:
   - Covered by existing theory with no computation (Prop. 1(ii) alone; never stated in print): A8 (20160) and U4(2) = PSp(4,3) (25920). These are KNOWN-TRIVIAL and should not be presented as computational results.
   - Not covered by any existing theorem (genuinely new if the explicit factorizations verify):
     - L2(29): {21, 35, 42, 70, 84, 87, 105}
     - L2(31): {40, 48, 62, 80, 120}
     - L3(4): {35, 70, 140}
     - L2(37): {57, 148}
     - L2(32): {12, 24, 44, 48, 88, 93, 96, 176}
     - L2(41): {28, 35, 56, 70, 105, 120, 123, 140}
     - L2(43), L2(47), U3(4), L2(53): their full filtered lists
     - The completed part of L2(49)
     - M12 a = 135 and 297 are NOT new. BGV already did them; reproducing them is only a sanity check.
   - The "< 29120" theorem therefore needs new work for exactly L2(29), L2(31), L3(4) and L2(37). A8 and U4(2) are free.
   - The groups past Sz(8) (L2(32), L2(41), L2(43), L2(47), U3(4), L2(53)) are new individual results. They do not extend the uniform bound, because Sz(8) (29120) and L2(49) (58800) are unresolved.

3. Kourovka status. 20.37 is UNMARKED (no *, no ♯) in arXiv:1401.0300v50 (2 Nov 2026). It is also unmarked in the newer website main file 2026/11/21tkt-1.pdf, which incorporates the December 2026 update posted 30 Nov 2026. The text is unchanged: only the "Comment of 2025". 20.37 does not appear in the December 2026 update file (21upd-1.pdf), and it is absent from the Archive of solved problems. Archive 19.35 (k-fold) is answered "No", with Bergman A4 (2,3,2) and McCulloch for all k >= 3.

WHAT REMAINS OPEN: 20.37 in general, i.e. all nonabelian simple groups of order > 10 000 except those we settle. Open in the literature:
- PSL(2,q) for general q (Hooshmand's Question V; MO 518284, 2026-11-28)
- M12 (270, 352)
- Sz(8)
- L2(49)

BEST KNOWN BOUNDS/PARTIAL RESULTS (literature): all groups with nonabelian composition factors of order <= 10 000 (BGV); solvable groups; weakly-CLT groups; groups with a suitable subgroup chain (Bergman/BGV Prop. 2); M12 except a = 270 (BGV). No counterexample is known.

QUERIES RUN (all 2026-11-30):
1. WebSearch: factorization finite simple group two subsets given sizes Hooshmand problem PSL(2,q) 2026
2. WebSearch: "2-factorizable" OR "CFS property" finite simple groups order 10000 extended arXiv
3. WebSearch: Bildanov Goryachenko Vasil'ev "Factoring nonabelian finite groups into two subsets" cited
4. Semantic Scholar API: forward citations of arXiv:2005.12003, DOI 10.1080/00927872.2021.1884254 and DOI 10.33048/semi.2020.17.046
5. WebFetch: arxiv.org/abs/2006.06396, plus pdftotext of v1
6. curl + pdftotext: arXiv 2005.12003 (BGV Prop. 1, Prop. 2, Lemma 2.2, Table 1) and 2608.08928 (Bergman Thm 1.1)
7. curl + grep: arXiv 2102.08605v6, 2610.39463, 2607.20569, 2512.22900 for "10 000", "20.37", "k = 2", PSL, M12 and Sz; read Kabenyuk Lemmas 5.1-5.6
8. arXiv API (sorted by submission date): all:Hooshmand; abs:"factorizations of finite groups"; abs:factorization AND subsets AND "finite group"; abs:Kourovka AND factorization; abs:factorizable AND "simple groups"; all:Kabenyuk; abs:"product of two subsets" AND cat:math.GR; abs:"logarithmic signature"; abs:factorization AND subsets AND cat:math.GR
9. curl + grep of the new hits: 2602.06770, 2611.35385, 2610.15826, 2611.22959, 2611.08171, 2607.08805, 2602.22876
10. arXiv abs page for 1401.0300 (latest version v50) plus a full-text grep for 20.37 and 19.35
11. WebFetch/curl: kourovkanotebookorg.wordpress.com (December 2026 update, posted 30 Nov 2026); downloaded 21upd-1.pdf and 21tkt-1.pdf and grepped both for 20.37 and Hooshmand
12. WebSearch: "M12" OR "Mathieu group" factorization into two subsets 270 352 Hooshmand problem
13. WebSearch: Kourovka 20.37 Hooshmand subsets |A|=a |B|=b G=AB solved OR counterexample 2026
14. WebSearch: mathoverflow factorization finite group into two subsets of prescribed sizes simple group PSL(2,q) "exact cover"
15. WebSearch: AI solved Kourovka problem factorization subsets Hooshmand GPT OR Gemini OR Claude OR Aristotle 2026
16. WebSearch: "Suzuki group" Sz(8) factorization into two subsets sizes 35 832 OR "logarithmic signature" Sz(8)
17. StackExchange API: MO questions 155986, 177747 and 316262, an excerpt search for "factorization subsets finite group Hooshmand", and MO 518284 with its answers
18. zbMATH Open API: ti:factoriz* any:subsets py:2021-2026 cc:20D60; au:Hooshmand; the BGV title
19. WebFetch: tandfonline Hooshmand 2021 (403)
20. WebSearch: Hooshmand "Basic results on an unsolved problem about factorization of finite groups" PSL(2,q) question

SOURCES CHECKED:
- arXiv:2005.12003 (BGV): the bound is 10 000. Prop. 2 is only the prime-index chain. M12 a = 270 is open.
- arXiv:2608.08928v2 (Bergman): chain sub-multiset theorem. It says the k = 2 question is open. By the top-step argument it is subsumed by Prop. 1(ii) for our groups.
- arXiv:2607.20569v3 (McCulloch): the k = 2 case reduces to Bergman, and it calls 20.37 "still open".
- arXiv:2102.08605v6 (Kabenyuk, Oct 2026): "All finite simple groups of order at most 10000 are 2-factorizable". Lemma 5.6 is the double-coset method. Remark 3.7 gives k >= 3 obstructions only.
- arXiv:2610.39463 (Hooshmand-Kabenyuk, 29 Oct 2026): calls 20.37 "a challenging open question". Its subject is subindices.
- arXiv:2512.22900, 2504.11503, 2604.08724: restate the 10 000 status.
- arXiv:2006.06396 (Gasimli 2020, WITHDRAWN): claimed M12 a = 270 and L3(4) a = 35, 70, 140 via an invalid "switch" rule. It is not valid prior art, but must be cited and distinguished.
- arXiv:2602.06770, 2602.22876, 2611.22959, 2611.08171 (Kabenyuk 2026): s-factors, infinite and countable groups. Not relevant.
- arXiv:2610.15826 and 2611.35385 (Kreher-Li-Stinson, Oct/Nov 2026): (λ,μ)-fold factorizations, small groups computationally. They do not address 20.37 or simple groups of order > 10 000.
- arXiv:2607.08805 (Hooshmand): subindices of Z_n. Not relevant.
- Semantic Scholar forward citations (BGV: 13 papers, Hooshmand 2021: 12 papers): all are listed above or irrelevant (exhaustion numbers, complete factorizations of abelian groups, constructions of S_n factorizations, subindices and subfactors). None extends past 10 000.
- zbMATH: no further relevant documents. Reviews are unavailable for licensing reasons.
- Kourovka v50 and the website December 2026 update (30 Nov 2026): 20.37 is unmarked and unchanged, and is not in the Archive.
- MO 518284 (Hooshmand, 2026-11-28, 0 answers): 20.37 is open, known up to 10 000; asks about PSL(2,q), q >= 13.
- MO 155986 (2014; answers by Isaacs and Woodroofe): solvable groups, the prime-index argument, A6/A7/A8 by the filter; L2(8) is the first open case.
- MO 177747 (Mueller): L2(8).
- One WebSearch summary claimed "the answer is YES - AI solution confirmed by E. I. Khukhro". This is UNSUPPORTED and contradicted by the primary sources: the Kourovka main file and December update show no mark on 20.37. It is an LLM-summary conflation with other entries.
- arXiv:2607.17477 and 2608.29219 (AI-assisted Kourovka solutions, from the earlier lit check; snippet re-confirmed): 20.37 is not included.
- Not accessed: the Hooshmand 2021 full text (403), Google Scholar (no direct access), and the full MLS literature for PSL(2,q), Sz(q) and U3(q).

NOTES:
- Write-up framing:
  - The theorem "every finite group whose nonabelian composition factors have order < 29120 is in F" adds L2(29), L2(31), A8, L3(4), L2(37) and U4(2) to BGV. Of these, A8 and U4(2) follow from BGV Prop. 1(ii) directly and should be credited as such.
  - L3(4) has the same order as A8 and has remaining a = {35, 70, 140}. That is consistent with Gasimli's (withdrawn) list, which is an independent check on our filter.
- The novelty depends entirely on the verification of the explicit factorizations: the independent GAP check in compute/verify_logs. The literature contains no competing result.
- Hooshmand posted on MO two days ago. A public answer or preprint could appear soon, so re-check before release.
