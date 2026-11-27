# Literature check: binary-determinant-spectrum (date: 2026-11-27)

VERDICT: OPEN (confidence med-high) for 0-1 order 11 (= +-1 order 12) and 0-1 orders >= 13 (+-1 orders >= 14).
The statement on the list is accurate: 0-1 order 12 (+-1 order 13) is SOLVED (Brent-Orrick-Osborn-Zimmermann 2011), which is why the MO answer skips it. Nothing proven about order 11 after 2005 turned up. I traced forward citations of BOOZ 2011 and of Orrick 2005.

Indexing used here: m = order of the 0-1 matrix and n = m+1 = order of the +-1 matrix. The +-1 "normalized determinant" |det R_n|/2^(n-1) equals |det| of an m x m 0-1 matrix.

## CITATION(S)
- W. P. Orrick, "The maximal {-1,1}-determinant of order 15", Metrika 62 (2005) 195-219, arXiv:math/0401179, Section 6. Proves the full spectra for +-1 orders 9 and 11 (0-1 orders 8 and 10). Method: enumerate Gram candidates with threshold = first gap, then show that candidates at gap values do not decompose. For n=11 there were 196 candidates. Only the gap values 300, 306 and 324 needed non-decomposition proofs. The method is explicitly for odd orders only.
- M. Zivkovic, "Classification of small (0,1) matrices", LAA 414 (2006) 310-346, arXiv:math/0511636. Classifies A_8 into about 2.0e8 phi-classes (row/column permutations plus transpose), which took about a month on 5 PCs. Gets D_9 (0-1 order 9 = +-1 order 10) by bordering every class. Also gives lower bounds on a_n for 10 <= n <= 19 (the source of a(11) >= 739). Estimates that classifying A_9 would cost about 1000 times more.
- R. P. Brent, W. Orrick, J. Osborn, P. Zimmermann, "Maximal determinants and saturated D-optimal designs of orders 19 and 37", arXiv:1112.4160, Section 8, Theorem 5. Proves the full spectrum for +-1 order 13 (0-1 order 12). First gap is 2173. The Gram search with d_min = 2173*2^12 gave 8321 candidates in 73 min, and decomposition took 48 s. 1643 candidates decompose, giving 130 values in [2174, 3645].
- Orrick-Solomon spectrum pages (archived): https://web.archive.org/web/20200215015425/http://www.indiana.edu/~maxdet/spectrum.html (last modified 16 Apr 2010). It says: "known up to size n=11 and for n=13. Conjectures have been formulated up to size n=22". Conjectured pages exist for n = 12 and 14..17.

## Exact frontier (0-1 order m)
| m (0-1) | n (+-1) | status | A013588(m) | A089472(m) (# distinct dets incl. sign) |
|---|---|---|---|---|
| <=6 | <=7 | interval [0, maxdet] | 2,2,3,4,6,10 | 1,2,3,5,7,11,19 (m=0..6) |
| 7 | 8 | known (Metropolis 1971; Craigen) | 19 | 43 |
| 8 | 9 | known (Zivkovic; Charalambides; Orrick) | 41 | 91 |
| 9 | 10 | known (Zivkovic, exhaustive) | 103 | 227 |
| 10 | 11 | known (Orrick 2005, Gram method) | 269 | 587 |
| **11** | **12** | **OPEN; conjectured spectrum only** | **>= 739 (conj. = 739)** | **>= 1623 (conj. = 1623)** |
| 12 | 13 | **PROVEN** (BOOZ 2011) | 2173 | **4605** (OEIS still lists ">= 4605"; this is stale) |
| 13 | 14 | open, conjectured | >= 6739 | >= 14365 |
| 14 | 15 | open, conjectured | >= 21278 | >= 44535 |
| 15 | 16 | open, conjectured | >= 69259 | >= 145273 |
| 16 | 17 | open, conjectured | >= 230309 | >= 476947 |

Conjectured spectrum for 0-1 order 11 / +-1 order 12 (Orrick-Solomon page spectrum12.html, created 3 Aug 2009):
[0,738] [740,765] [767,769] [771,774] [776,777] [779,780] [783,786] [788,789] [792,793] 795 [797,798] [800,801] 805 807 810 816 [818,819] 825 [832,833] 837 840 848 864 873 882 891 896 945 972 1024 1053 1215 1458.
This set has 811 positive values, so 2*811+1 = 1623, which matches the OEIS lower bound. The maximum, 1458 = 12^6/2^11 (Hadamard order 12), is certain.

## WHAT REMAINS OPEN, exactly (0-1 order 11)
All values in [1, 738] and the 73 conjectured values above 738 are realized by explicit matrices (lower bounds). What is missing is a non-existence proof: no 11x11 0-1 matrix has |det| equal to any of the 1458 - 811 = 647 integers in [739, 1457] that are not in the conjectured list. The first of these is 739. Even the single value A013588(11) = 739 is unproven, since that requires ruling out |det| = 739. Above about 1053 the gaps are near-Hadamard and should be easy. The hard region is the 739-1000 band.

Order 12 was done but 11 was not because Orrick's Gram method works on odd +-1 orders. For odd n, rows can be parity-normalized so that Gram off-diagonal entries are all ≡ n (mod 4) and nonzero, which gives a rigid structure. For even n = 12, off-diagonal entries can be 0, ±2, ±4, ... (≡ 0 or 2 mod 4 depending on row-parity class), so there are vastly more candidate Gram matrices. The even orders that are done (+-1 orders 8 and 10) used exhaustive classification (Zivkovic), not the Gram method.

## Computational cost estimates (my estimates, not from the literature)
- Zivkovic route (classify A_10 up to row/col permutation plus transpose, then border to get D_11): about 2^100/(10!^2 * 2) ≈ 5e16 classes. A_8 had 2.0e8 classes and took a CPU-month in 2001. Infeasible.
- Gram route at +-1 order 12 with threshold 739*2^11: det G >= 739^2 * 2^22 ≈ 2.29e12, which is about 0.257 of the Hadamard bound 12^12. That is about the same relative threshold as the successful order-13 run (2173*2^12 squared / 13^13 ≈ 0.26). However, even-order Gram matrices allow 0 and ±2 entries, each costing only about 2*4/144 in log det. A crude count gives up to about 24 off-diagonal ±2 pairs, roughly 1e12 to 1e13 symmetry classes, versus 8321 in the odd case. On top of that, decomposition is harder at even order. Unless a sharper even-order normalization exists, a full direct run probably needs major engineering (perhaps 1e4 to 1e6 core-hours, highly uncertain).
- Incremental path: verify the conjectured spectrum above a threshold T and lower T step by step. For T ≈ 946 the relative threshold is (946/1458)^2 ≈ 0.42, which is much easier. This gives publishable partial results ("spectrum correct above T").
- Alternative: run a row-by-row canonical augmentation search on 11x11 0-1 or 12x12 +-1 matrices, pruning with Gram / Hadamard-type bounds on partial row sets (D-optimal design style), restricted to det ≥ 739. Pruning is weak early because there is only a factor of about 2 of slack against the maximum.

## BEST KNOWN BOUNDS / PARTIAL RESULTS
- Exact spectra: 0-1 orders <= 10 and order 12.
- Asymptotic results, which do not touch finite cases: Paseman a_n >= 2F_{n-1}; Shah (LAA 645, 2022) a_n >= 2^n/(201 n); Shitov (Nov 2025, ResearchGate "The range of 0-1 determinants is large") shows [0, exp(0.5 n ln n - 7 n ln ln n)] is in D_n for large n. Shitov's result also answers Paseman's side question on the MO post (a better-than-exponential contiguous range).
- Sfyrakis 2022 (Research in Mathematics, doi 10.1080/27684830.2022.2088079; also a Hill Publishing version) only gives algorithms and timings for n = 7, 8. It is not progress.

## QUERIES RUN (all 2026-11-27)
1. OEIS fetch: A013588, A089472, A089479 (WebFetch) and A013588, A089472, A003432 (curl text format).
2. Archived Orrick-Solomon spectrum.html, spectrum12/13/14.html (curl via web.archive.org).
3. WebSearch: "spectrum of the determinant function {-1,1} matrices order 13 Brent Orrick Osborn Zimmermann proof"
4. WebSearch: "\"determinant spectrum\" binary matrices order 11 OR 12 complete computation arXiv"
5. Semantic Scholar API: forward citations of arXiv:1112.4160 (9 citing papers) and arXiv:math/0401179 (about 33 citing papers).
6. WebSearch: "\"Theoretical construction and algorithms specifying determinants of ±1 matrices of the spectrum\""; Crossref API and hillpublisher abstract.
7. pdftotext greps of arXiv 1112.4160, math/0401179, math/0511636, 2104.06756 (survey), 2308.10214 (Chan-Pak), 2006.04701 (Shah).
8. WebSearch: "smallest positive integer not determinant 11x11 0-1 matrix 739"
9. WebSearch: "spectrum of determinants ±1 matrices order 12 complete 2024 OR 2025 OR 2026"
10. WebSearch: "mathoverflow determinant values 0-1 matrices spectrum gaps Orrick"
11. arXiv API (export.arxiv.org): 6 queries, all of which timed out or returned nothing. I could not access it, so arXiv listing search was done via web search instead.
12. WebSearch: "\"The range of 0-1 determinants is large\""
13. WebSearch: "arxiv 2025 2026 determinants of 0-1 matrices every integer value range spectrum new results"
14. WebSearch: "AI AlphaEvolve OR GPT OR \"SAT solver\" determinant spectrum binary matrix gaps Hadamard maximal determinant 2025"
15. Wikipedia raw "List of mathematical discoveries made with artificial intelligence" grep for determinant / binary matrix / spectrum.
16. WebSearch: "Brent Osborn determinant spectrum \"order 12\" ±1 matrices conjectured spectrum Gram even order"
17. StackExchange API: MO answer 358430 and its comments (WebFetch of mathoverflow is blocked).
18. WebSearch: "\"739\" determinant \"(0,1)\" OR \"0-1\" OR \"binary\" matrices order 11 gap first missing determinant proof"
19. zbMATH Open API: "determinant spectrum (0,1) matrices", "range determinant function 0-1 matrices", "spectrum determinant ±1 matrices".

## SOURCES CHECKED
- https://oeis.org/A013588: data runs to a(10)=269. Comment (Pfoertner, Jan 2020): "first term needing verification is a(11) >= 739"; a(12)=2173 verified by BOOZ. Last edit Jul 2025 (Shah comment).
- https://oeis.org/A089472: data to a(10)=587. Lower bounds a(11)>=1623, a(12)>=4605; the a(12) bound is stale, since S_13 is proven and gives exactly 4605. Last edit Feb 2026.
- https://oeis.org/A003432: maxdet 0-1 order 11 = 1458, order 12 = 3645. No spectrum news.
- https://oeis.org/A089479: this is about permanents, not determinants; the task prompt mislabels it. Irrelevant.
- Archived spectrum.html (2010): known for n <= 11 and n = 13; conjectured for 12 and 14-17 (the text says "up to 22").
- Archived spectrum12.html: the conjectured list given above.
- Archived spectrum13.html: proven list, matches BOOZ Theorem 5.
- arXiv:1112.4160 (BOOZ), Section 8: order-13 proof details and timings. States "spectrum known for n <= 11 and (here) n=13".
- arXiv:math/0401179 (Orrick), Section 6: n=9 and n=11 proofs via Gram candidates. The method is for odd orders.
- arXiv:math/0511636 (Zivkovic): D_9 by bordering all 1.997e8 classes of A_8, plus cost estimates.
- arXiv:2104.06756 (Browne-Egan-Hegarty-O Cathain survey 2021): no mention of spectrum progress.
- arXiv:2308.10214 (Chan-Pak): cites A013588 for asymptotics only.
- arXiv:2006.04701 (Shah): asymptotic lower bound. Says best finite lower bounds are Zivkovic's for n <= 19.
- ResearchGate 397595060 (Shitov, 2025): asymptotic range result only.
- Sfyrakis 2022 (T&F, returned 403; abstract read via Hill Publishing): algorithms for n = 7, 8 only.
- Semantic Scholar forward citations of BOOZ: 2012-2026 maxdet papers (including 2608.22518, "New Records ... Dimensions 51, 107, ..."). Judging by title and subject, none concern the spectrum; I did not open each full text.
- Semantic Scholar forward citations of Orrick 2005: 2025-2026 papers on roots-of-unity, ternary and Hankel maxdet and on designs. None on the {0,1} spectrum by title.
- MO answer 358430 and its comments (2020): only Shah's asymptotic improvement. No finite-order resolution.
- Wikipedia list of AI math discoveries: nothing on the determinant spectrum (there is a Hadamard-matrix-orders item, which is unrelated).
- zbMATH: Metropolis 1971 and BOOZ. Nothing newer on the spectrum.

## NOTES
- The problem statement is accurate, but it should be pinned as: prove the Orrick-Solomon conjectured spectrum for 0-1 order 11, i.e., rule out the 647 gap values in [739, 1457]. Order 12 is already done, so don't target it.
- A cheap, notable sub-target is A013588(11) = 739 alone (739 is prime). Even more modest: prove the conjecture above some threshold T.
- OEIS A089472 a(12) = 4605 can be upgraded from a lower bound to exact, citing BOOZ Theorem 5. A013588's data could also add a(12) = 2173 (the comment says verified, but it is not in the data). This is an easy contribution.
- Caveat on confidence: I could not access the arXiv API, MathOverflow directly, Google Scholar, or the T&F full text. A private or unpublished Orrick computation for order 12 cannot be excluded. Orrick's 2005 paper says a description of the constructive method was "to appear elsewhere".
