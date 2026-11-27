# Literature check: Hoffman–Singleton decomposition of K_50

```
VERDICT: OPEN (confidence med-high)
```

## CITATION(S)
- D. B. West, open problems page "Hoffman-Singleton Decomposition of K_50", http://dwest.web.illinois.edu/openp/hoffsing.html (no resolution recorded).
- J. Šiagiová, M. Meszka, "A covering construction for packing disjoint copies of the Hoffman–Singleton graph into K_50", J. Combin. Des. 11 (2003) 408–412. **5 edge-disjoint copies**, built with voltage graphs/lifts; all five share a common automorphism group of order 25.
- R. Kalinowski, M. Meszka (eds.), Research Problems, Fourth Cracow Conf. (Czorsztyn 2002), Discrete Math. 307 (2007) 1545–1549 (the problem as posed by A. Rosa).
- UofL Summer 2009 Research Workshop problem list, Problem 7 (presented by A. Kézdy, credited there to van Dam, Klin, Muzychuk), https://dwest.web.illinois.edu/regs/09probl2.pdf. Says: "Their packing is maximal, in that no further copies ... can be added to their packing. Consequently, the answer is either 5, 6, or 7."
- E. R. van Dam, M. Muzychuk, "Some implications on amorphic association schemes", JCTA 117 (2010) 111–127. Asks whether some SRG(50,21,8,9) splits into 3 copies of HS (related subproblem).
- P. J. Cameron, S. M. Cioabă, "A graph partition problem", Amer. Math. Monthly 122 (2015) 972–982, arXiv:1408.0371: "At present time, it is not known if it is possible to decompose K50 into seven Hoffman–Singleton graphs."
- M. Mačaj, "On packings of disjoint copies of the Hoffman–Singleton graph into K50", talk, WL2018 (Pilsen, July 2018), abstract in https://www.iti.zcu.cz/wl2018/Booklet.pdf p.28: "Using methods of J. Šiagiová and M. Meszka, we answer these questions [7 HS in K50; 3 HS in SRG(50,21,8,9); 4 HS in SRG(50,28,15,16)] under the condition that all HoSis share a non-trivial automorphism." The abstract does not state the answers, and I found no paper.
- D. Wilsch, M. Mačaj, "Hoffman–Singleton graph and ovals in the projective plane of order 5", talks at the 11th PhD Summer School in Discrete Math (FAMNIT, 2023), the Bratislava graph theory seminar (25 Apr 2024) and CSGT 2024 (Trojanovice, June 2024). They classify all edge-disjoint quintuples of HS sharing an automorphism group of order 25 (the Šiagiová–Meszka setting) via special sets of ovals in PG(2,5). Each abstract still calls the 7-copy question "a long-standing open problem". I found no paper.
- Petersen analogue: A. J. Schwenk, Advanced Problem 6434, Amer. Math. Monthly 90 (1983) 403. Solutions by Schwenk and by O. P. Lossers in Monthly 94 (1987) 885–887: K_10 is not 3 Petersen graphs (eigenvalue argument). T. S. Michael gave a counting proof (Bull. ICA 39 (2003) 64–66). Two edge-disjoint Petersens exist, and the complement of their union is forced (Cameron–Cioabă discussion).

## WHAT REMAINS OPEN
- Whether K_50 decomposes into 7 copies of HS.
- Whether even **6** pairwise edge-disjoint copies exist.
- Neither 6 nor 7 has been ruled out in general in any source I found.
- The restricted case is reportedly settled in unpublished work. Mačaj (WL2018) says he answered it when all copies share a non-trivial common automorphism, but the outcome is not in the public abstract. If the answer were "yes", it would almost certainly have been publicized as a solution, so it is probably "no" under that symmetry assumption. **This is inference only, not verified.**

## BEST KNOWN BOUNDS/PARTIAL RESULTS
- Lower bound: **5** edge-disjoint copies (Šiagiová–Meszka 2003, common automorphism group of order 25). Their specific packing is maximal: it cannot be extended to 6 (Kézdy/UofL 2009 note).
- Upper bound: 7, from the trivial count 7·175 = 1225 = C(50,2).
- No published eigenvalue or representation-theoretic obstruction for 6 or 7.
  - The 2009 UofL note explicitly invites adapting Schwenk's argument.
  - Cameron–Cioabă (2015) and later sources still list the problem as open.
  - Quick sanity check of why the direct Schwenk argument fails: HS has spectrum 7^1, 2^28, (−3)^21. Two eigenvalue-2 eigenspaces of dimension 28 inside the 49-dim space 1^⊥ meet in ≥7 dimensions. A common vector x gives (A_3+…+A_7)x = −5x. That is not contradictory, since −5 = 2·2 − 3·3 (two eigenvalue-2 and three eigenvalue-(−3) contributions) is attainable. So there is no immediate contradiction, unlike Petersen, where the required value is out of range.
- Related: Koolen–Rehman–Yang (arXiv:1806.11325) show HS is not 2-integrable. This is not a packing result.
- Classification (Wilsch–Mačaj, unpublished, 2023–2024): all 5-packings with a common Z_5×Z_5-type group of order 25 correspond to special oval sets in PG(2,5).

## QUERIES RUN (all 2026-11-27)
1. WebFetch: West's page hoffsing.html.
2. WebSearch (general web): "decomposition of K_50 into Hoffman-Singleton graphs"
3. WebSearch: "\"Hoffman-Singleton\" edge-disjoint copies K50 Šiagiová Meszka"
4. WebSearch: "Mačaj Hoffman-Singleton packing K50 automorphism arXiv"
5. WebSearch: "\"Hoffman-Singleton\" \"six\" OR \"6\" edge-disjoint copies K_50 packing"
6. WebSearch: "Wilsch Mačaj ovals projective plane order 5 Hoffman-Singleton quintuples paper"
7. WebSearch: "\"Hoffman-Singleton\" decomposition complete graph seven copies SAT solver computer search"
8. WebSearch: "Jørgensen Hoffman-Singleton graph edge-disjoint copies K50 strongly regular decomposition"
9. WebSearch: "van Dam Muzychuk amorphic \"Hoffman-Singleton\" SRG(50,21,8,9) three copies"
10. WebSearch: "\"Some implications on amorphic association schemes\" Hoffman-Singleton decomposition question"
11. WebSearch: "Hoffman-Singleton graph packing K50 2025 OR 2026 arXiv new result seven copies nonexistence"
12. WebSearch: "Wilsch Hoffman-Singleton ovals thesis Comenius University 2024 OR 2025 packing"
13. StackExchange API: MO answer 450325 body and comments (no comments returned). MO search excerpts "Hoffman-Singleton K50" returned nothing. A direct WebFetch of mathoverflow.net was blocked.
14. Semantic Scholar API search: HTTP 429 (rate-limited), **not accessed**.
15. OpenAlex: works search "covering construction packing disjoint copies Hoffman-Singleton", then **forward citations** of W1972559621 (Šiagiová–Meszka). Only 3 citing works are indexed: van Dam–Muzychuk 2009/10, Cameron–Cioabă 2015, Cracow problems 2007.
16. arXiv API: abs:Hoffman AND abs:Singleton, newest 50. I scanned titles and abstracts through 2026-11-19 and grepped the full text of 2610.04815, 2604.20890, 2604.06538, 1911.06160, 2604.23037, 1806.11325 and 2412.08813 for K50/packing/Meszka. None addresses the packing.
17. Full-text grep (pdftotext) of: FAMNIT 2023 abstracts, CSGT 2024 abstracts, WL2018 booklet, UofL 2009 problem list, arXiv:1408.0371.

## SOURCES CHECKED
- http://dwest.web.illinois.edu/openp/hoffsing.html: open; 5 copies by Meszka–Šiagiová; no update.
- https://mathoverflow.net/a/450325 (via SE API): a verbatim copy of West's page; score 12; no comments via the API.
- https://dwest.web.illinois.edu/regs/09probl2.pdf: the S–M packing is maximal; answer ∈ {5,6,7}; suggests adapting Schwenk; mentions T. S. Michael's counting proof for Petersen.
- https://arxiv.org/pdf/1408.0371 (Cameron–Cioabă): open as of 2014/2015.
- https://www.iti.zcu.cz/wl2018/Booklet.pdf: Mačaj 2018 abstract; answered under the common non-trivial automorphism assumption; outcome not stated.
- https://conferences.famnit.upr.si/event/29/attachments/51/250/book-of-abstracts-2023.pdf: Wilsch (with Mačaj); classification of quintuples; problem still open.
- https://graphs.vsb.cz/csgt2024/files/abstracts.pdf: Wilsch–Mačaj CSGT 2024; same, plus a search for oval sets in higher-order planes.
- https://new.dcs.fmph.uniba.sk/index.php/Seminare/SeminarZTeorieGrafov: Wilsch seminar 25.4.2024; same abstract.
- https://fmph.uniba.sk/.../seminar-z-algebratickej-teorie-grafov-jana-siagiova-15122017/: Šiagiová talk Dec 2017; still 5 copies, max 7.
- OpenAlex forward citations of Šiagiová–Meszka: only 3 citers, none resolves the problem.
- arXiv:1806.11325: HS not 2-integrable (irrelevant to packing).
- arXiv:2604.23037 (Conway-99 SAT): only finds HS as an SRG; no packing.
- arXiv:2604.06538 (van Dam–Koolen–Xiong, almost amorphic schemes, v2 Oct 2026): no HS mention.
- Jørgensen: I found no work by L. K. Jørgensen on HS packings; his work is on directed SRGs. Nothing relevant.
- **Not accessed**: Wiley full text of the Šiagiová–Meszka paper; the van Dam–Muzychuk JCTA full text (I relied on the WL2018 abstract's description of their question); Google Scholar "cited by" (no access); Semantic Scholar (rate-limited); zbMATH.

## NOTES
- West's statement matches the original. The natural refinement is "max number of edge-disjoint HS in K_50 ∈ {5,6,7}".
- A 6-packing does not automatically give 7: the complement of 6 copies is 7-regular but need not be HS.
- **Main risk to novelty:** the Bratislava group (Mačaj, Wilsch, Šiagiová) has unpublished classification results under symmetry assumptions (a common automorphism of order 25, or any non-trivial common automorphism). A computer search over symmetric packings would likely duplicate their work. Any nonexistence claim for 7 under a symmetry assumption may already be known to them.
- Open genuinely: the asymmetric case, and a 6-packing extending a packing other than S–M.
- A spectral/representation-theoretic nonexistence proof of the 7-decomposition would be new; none is published.
- Lower confidence because the WL2018 and Wilsch results are only in abstracts and Google Scholar was not accessible.
