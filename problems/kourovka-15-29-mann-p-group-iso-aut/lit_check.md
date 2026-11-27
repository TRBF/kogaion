# Literature check: Kourovka 15.29 (Mann / Berkovich) -- p-groups G with Aut(G) ~= G, other than D_8

VERDICT: PARTIALLY SOLVED. The general question is still OPEN (confidence: medium-high).
Kourovka v50 (2 Nov 2026) still lists it as unsolved, with no comment. Partial result: Abdollahi–Rahmani (2022) rule out every p-group of coclass <= 4.

CITATION(S):
- A. Abdollahi, N. Rahmani, "Groups of prime power order isomorphic to their automorphism groups",
  Bull. Iranian Math. Soc. 48 (2022), no. 5, 2079-2087, doi:10.1007/s41980-021-00637-0 (online Sept 2021).
  Main result, as quoted in the abstract and snippets: there is no non-trivial finite p-group of coclass <= 4, other than D_8,
  that is isomorphic to its automorphism group. FULL TEXT NOT ACCESSED (Springer paywall/redirect; zbMATH review
  withheld for licensing reasons; Semantic Scholar shows CLOSED access, abstract elided). My summary is based on the abstract only.
- G. Cutolo, H. Smith, J. Wiegold, "p-groups of maximal class as automorphism groups", Illinois J. Math. 47 (2003) 141-156.
  Classifies the p-groups of maximal class that are Aut of some group. Helleloid's thesis summarises it as: "the only p-group of
  maximal class which is the automorphism group of a finite p-group is D_8". This covers coclass 1.
- A. Abdollahi, N. Rahmani, "Automorphism groups of 2-groups of coclass at most 3", Bull. Malays. Math. Sci. Soc. 43 (2020)
  2313-2320, arXiv:1807.08358. Determines which 2-groups of coclass 2 and 3 have a 2-group as automorphism group (needed because Aut(G) ~= G with G a 2-group forces Aut(G) to be a 2-group).
- G. Helleloid, PhD thesis (Stanford 2007), arXiv:0711.2816, p.10: "it is not known whether or not there exist finite
  non-trivial p-groups G other than D_8 with Aut(G) ~= G."

WHAT REMAINS OPEN:
- Every p-group of coclass >= 5, for every prime p, including odd p. I found no paper that excludes odd p in general.
- I found no published exhaustive computer search over SmallGroups (2^8, 2^9, 3^7, ...) for Aut(G) ~= G.

BEST KNOWN BOUNDS / PARTIAL RESULTS:
- Coclass <= 4: only D_8 (Abdollahi–Rahmani 2022). Maximal class: only D_8 (Cutolo–Smith–Wiegold 2003).
- What follows from this (my own inference, not stated in any source I read):
  * A group of order p^n with n <= 5 has coclass <= 4, so all orders <= p^5 are covered for every p.
  * Abelian G is impossible. Aut(G) ~= G abelian forces G to be cyclic, and |Aut(C_{p^n})| = p^{n-1}(p-1) != p^n.
  * So every order <= p^6 is excluded: at order p^6, the non-abelian groups have coclass <= 4.
  * At order p^7, classes >= 3 have coclass <= 4 and are covered. Class-2 groups of order p^7 (coclass 5) are the
    smallest case not covered by this argument. For p=2, that means the class-2 groups of order 128.
  * Abdollahi–Rahmani may well already do this order reduction; I could not check because I could not read the full text.
- Necessary conditions anyone can use: Aut(G) ~= G for a p-group G forces Aut(G) to be a p-group with |Aut(G)| = |G|.
  Gaschütz shows Out(G) != 1. By Kizmaz (arXiv:2611.29482, Nov 2026, proving Berkovich's Kourovka 4.13), G has a non-inner
  automorphism of order p. Here G/Z(G) ~= Inn(G) is isomorphic to a proper normal subgroup of G, of index |Z(G)|.
  This kind of counting is probably the engine of the coclass arguments.
- "Most" p-groups have Aut(G) a p-group (Helleloid–Martin 2007), so the obstruction "Aut is not a p-group" is generically unavailable.
  The real constraint is |Aut(G)| = |G| together with the isomorphism. |G| divides |Aut(G)| holds for many classes, but the general
  conjecture was disproved by González-Sánchez–Jaikin-Zapirain (2015, from memory, not re-checked).

QUERIES RUN (all 2026-11-27):
1. WebSearch: finite p-group isomorphic to its automorphism group other than dihedral group of order 8
2. WebSearch: Kourovka 15.29 Mann p-group isomorphic to automorphism group
3. WebSearch: mathoverflow group isomorphic to its own automorphism group p-group D8
4. WebFetch arXiv abs 2608.29219 (Ionin–Semidetnov, LLM-assisted Kourovka solutions)
5. curl + pdftotext of arXiv 2608.29219, grep for 15.29 / automorphism group / dihedral
6. curl + pdftotext of arXiv 1401.0300 (latest = v50, 2 Nov 2026), grep for 15.29
7. WebSearch: "Groups of Prime Power Order Isomorphic to Their Automorphism Groups" coclass
8. WebSearch: Abdollahi Rahmani "isomorphic to their automorphism groups" arXiv p-group
9. WebSearch: "Aut(G)\cong G" finite p-group "D_8" coclass 5 OR "order 2^9" OR "order 2^10"
10. WebSearch: groups isomorphic to their automorphism groups finite p-group 2024 OR 2025 OR 2026 arXiv
11. arXiv API: abs:"isomorphic to its automorphism group"; abs:"isomorphic to their automorphism groups"; au:Abdollahi AND ti:automorphism
12. curl + pdftotext arXiv 1807.08358
13. Semantic Scholar API: paper DOI:10.1007/s41980-021-00637-0 and its citations (0 citations); a second S2 query was rate-limited (429)
14. Crossref API for the same DOI (is-referenced-by-count = 0)
15. WebFetch mathoverflow search (FAILED: domain not fetchable); WebSearch site:mathoverflow.net p-group isomorphic to its automorphism group (no MO hits)
16. WebSearch: Malinowska "p-groups of maximal class as automorphism groups" D8 only
17. WebSearch: "automorphism group" "isomorphic to G" p-group odd order ...
18. WebFetch / curl projecteuclid PDF for Cutolo–Smith–Wiegold (FAILED: returned HTML/empty)
19. curl + pdftotext arXiv 0711.2816 (Helleloid), grep for relevant passages
20. WebSearch: "isomorphic to its automorphism group" groups of order 64 OR 128 OR 256 SmallGroups GAP 2-group
21. WebSearch: Kourovka 15.29 solved AI OR LLM OR "GPT" ...
22. WebSearch: OEIS orders of groups isomorphic to their automorphism groups
23. grep of Kourovka text for "G. Cat" (the search engine claimed 15.29 had an AI solution. That is FALSE: the "G. Cat" AI solution is for 15.26)
24. curl + pdftotext arXiv 2607.17477 and 2611.29482, grep for 15.29 / D8
25. zbMATH Open API: ti:"isomorphic to their automorphism groups" (only Abdollahi–Rahmani 2022; review text unavailable); broader 2019-2026 search (same single hit)
26. WebFetch / curl Springer article and PDF (FAILED: idp redirect / bot wall); unpaywall (FAILED: needs real email, not used)
27. WebSearch: Abdollahi Rahmani "coclass at most 4" ... researchgate
28. WebSearch: "Aut(G) ≅ G" p-group nilpotency class 2 ...
29. WebSearch: "p-groups of maximal class as automorphism groups" Illinois 2003 author
30. WebSearch: "automorphism group" isomorphic itself 2-group computer search order 2^9/512/1024 D_8 only p-group

SOURCES CHECKED:
- https://arxiv.org/abs/1401.0300 (v50, 2 Nov 2026): 15.29 is in the 15th Issue and listed without * or comment. Still OPEN per the Notebook.
- https://link.springer.com/article/10.1007/s41980-021-00637-0: the coclass <= 4 theorem, from the abstract only. Full text NOT accessed.
- Semantic Scholar / Crossref for that DOI: 0 recorded forward citations, so the forward-citation trace is empty.
  Google Scholar "cited by" was NOT checked (not accessible).
- https://arxiv.org/abs/1807.08358: 2-groups of coclass <= 3 whose Aut is not a 2-group. A preliminary result for the 2022 paper. Notes Aut(D_8) ~= D_8.
- https://projecteuclid.org/euclid.ijm/1258488144 (Cutolo–Smith–Wiegold 2003): maximal-class p-groups that are automorphism groups. PDF NOT accessed; content taken from Helleloid's summary.
- https://arxiv.org/abs/0711.2816 (Helleloid): states the problem is open (2007).
- https://arxiv.org/abs/2608.29219 (Ionin–Semidetnov, Aug 2026, LLM-assisted): does NOT treat 15.29.
- https://arxiv.org/abs/2607.17477 (van Doorn et al., Jul 2026, Kourovka solutions): does NOT treat 15.29.
- https://arxiv.org/abs/2611.29482 (Kizmaz, Nov 2026): proves Kourovka 4.13 (a non-inner automorphism of order p exists). A useful tool; does not address 15.29.
- https://oeis.org/A341298: complete groups. Notes D_8 and D_12 satisfy Aut(G) ~= G without being complete. Not p-group specific.
- MathOverflow: no relevant thread found by search. Direct fetch is blocked, so I could not verify directly.

NOTES:
- Attribution: the question is A. Mann's, recorded in the Notebook by Ya. G. Berkovich (15th issue, 2002).
- Do not trust search-engine summaries saying "15.29 solved by AI (G. Cat)". The Notebook's AI mark at line ~4228 belongs to 15.26.
- Some search summaries claim "no nilpotent group is isomorphic to its Aut" because nilpotent groups have outer automorphisms.
  That reasoning is WRONG: the isomorphism is abstract, not the conjugation map, and D_8 itself is a counterexample to the claim.
- Tractability: an exhaustive search of the class-2 (coclass >= 5) groups of order 2^7, 2^8, 2^9 and 3^7, 3^8 with AutPGrp is
  feasible and apparently unpublished. A negative search is only partial progress. A full proof for odd p would be a real
  result, but no existing argument covers it. Before claiming anything new, get the Abdollahi–Rahmani full text to see their
  method and whether they already did computations (for example, all groups of order 2^8 / 2^9).
