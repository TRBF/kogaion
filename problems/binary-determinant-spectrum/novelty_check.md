NOVELTY VERDICT: NEW (confidence medium-high). The result appears to be new, but the method is built from known ingredients (see "Known methods/lemmas" below).

# Novelty re-check: binary-determinant-spectrum (date: 2026-12-01)

Claim under test (UNVERIFIED in our pipeline): the determinant spectrum of 11x11 (0,1)-matrices, equivalently the normalized spectrum |det R|/2^11 of 12x12 +-1 matrices, is exactly the Orrick-Solomon conjectured set. Consequently A013588(11) = 739 and A089472(11) = 1623. Method: Gram-matrix enumeration at +-1 order 12 with threshold 739*2^11, using the two row-parity classes (Gram entries ≡ 0 mod 4 within a class and ≡ 2 mod 4 across classes). Then the 7,455 candidate Gram matrices whose determinants are not conjectured values are shown not to be of the form RR^T (frame search plus SAT).

```
VERDICT: OPEN as of 2026-12-01 (confidence med-high), i.e. our result would be NEW if verified.
CITATION(S): No paper, preprint, OEIS edit, MathOverflow post or web page proving the 0-1 order 11 / +-1 order 12 spectrum, or A013588(11)=739, was found.
WHAT REMAINS OPEN: everything in the claim, namely the non-existence of the 647 gap values in [739,1457] (0-1 order 11).
BEST KNOWN: spectra proven for 0-1 orders <= 10 (Metropolis, Craigen, Zivkovic, Orrick 2005) and 0-1 order 12 (BOOZ 2011, Thm 5). Order 11 is conjectured only (Orrick-Solomon page spectrum12.html, 2009).
```

## 1. Direct checks for a prior proof (all negative)
- **OEIS** (fetched 2026-12-01 in text format, plus /history):
  - A013588 data ends at a(10)=269. Its comment still says "The first term needing verification is a(11) >= 739" (Pfoertner 2020). The last comment is Shah, Jul 2025. The history page shows no pending or recent edits about a(11).
  - A089472 data ends at a(10)=587, with the comment "Lower bounds: a(11) >= 1623, a(12) >= 4605, ...". Its a(12) entry is still stale, although BOOZ 2011 makes 4605 exact.
  - A003432 has no spectrum news. Its newest links are 2026 papers unrelated to the spectrum.
- **Orrick's arXiv output** (arXiv API au:Orrick): no post-2011 paper on the maximal-determinant problem or the spectrum. The "describe it elsewhere" constructive method from Orrick 2005, §6, never appeared on arXiv. zbMATH lists Orrick's papers through 2011 (BOOZ), again with nothing on the spectrum.
- **Orrick 2005, explicit statements:**
  - §2: "even orders ... require a somewhat different approach, owing primarily to the absence of a canonical normalization ... Hence we will describe an algorithm that works for odd orders generally."
  - §6: the spectrum for orders 9 and 11 is proven by Gram candidates with threshold equal to the first gap. For even orders 8 and 10, the values were only exhibited, with "we believe to be complete lists". The completeness proofs there come from Zivkovic's exhaustive classification.
  - The constructive method for exhibiting determinants is "beyond the scope of this paper, and we intend to describe it elsewhere".
  - Order 12 is never attempted, because the odd-order parity normalization (Lemma 2.1) is unavailable at even orders.
- **BOOZ 2011** (arXiv:1112.4160 §8): "the spectrum was only known for orders up to 11". It then gives order 13, with conjectured spectra for 12 and 14-17 at the Orrick-Solomon site.
- **Brent-Osborn 2012** (arXiv:1208.3819, "On minors of maximal determinant matrices"): reproduces the spectra for n <= 11 in Table 1. Its "full-spectrum threshold" concerns minors of maxdet matrices and is not the order-12 spectrum.
- **Orrick on MathOverflow** (answer to Q18547, 2010-04-15): "D_n is really only known for n<=10 and n=12 [0-1 indexing] ... I do have high confidence that the listed sets D_n up to n=16 are not missing any values, even the ones that have not been proved complete." So Orrick himself regarded order 11 as unproven in 2010.
- **Forward citations** (Semantic Scholar, 2026-12-01):
  - Orrick 2005 (math/0401179) has about 33 citers through Nov 2026. These include new ones not in the earlier check: 2611.27591 (ternary upper bounds), 2611.08793 (order-of-addition designs), 2610.40679 (order 15 over third roots of unity), 2512.21060 (Ehlich-type designs, N ≡ 3 mod 4), and "Maximum Determinants of Binary Hankel Matrices" (2026). I read the abstracts of the arXiv ones. None touches the {0,1}/{+-1} spectrum.
  - BOOZ has 9 citers. None is about the spectrum.
  - Zivkovic 2006 has 23 citers. None classifies A_9 or A_10, and none computes D_10 or D_11.
  - Shah 2020 has 2 citers, both irrelevant.
- **MathOverflow** (StackExchange API search; WebFetch is blocked):
  - Q358385/A358430 (2020) is the source of this problem.
  - Q478263 has an answer from 2026-06-25 that cites only the A013588 asymptotics (Shah).
  - Q320965 (2019) and Q18547 (2010) contain no proof.
  - Nothing from 2023-2026 claims the order-11 spectrum.
- **AI or forum claims:** web searches for AI-assisted or GitHub claims found nothing. Wikipedia's "List of mathematical discoveries made with artificial intelligence" (raw, Dec 2026) has no determinant-spectrum entry.

## 2. Known methods/lemmas (credit these in any write-up)
1. **Gram-candidate enumeration plus non-decomposition to prove spectrum completeness.** The idea is to set the threshold at the first gap, list all candidate Gram matrices at or above it, and show that those with gap determinants are not RR^T.
   - Orrick, Metrika 62 (2005), §6, for orders 9 and 11.
   - Brent-Orrick-Osborn-Zimmermann, arXiv:1112.4160, §8, for order 13.
   - Our method is this method transplanted to even order 12. The strategy is not new.
2. **Gram-matrix search for maximal determinants** in general: Ehlich (1964); Moyssiadis-Kounias, Chadjipantelis-Kounias-Moyssiadis; Cohn; Orrick 2005; BOOZ 2011.
3. **The row-parity class structure at even order** is classical. For +-1 vectors of even length n, x·y ≡ n - 2(w(x)+w(y)) mod 4, where w counts -1 entries. Hence Gram entries are ≡ n mod 4 within a weight-parity class and ≡ n+2 mod 4 across classes. For n ≡ 2 mod 4 this is Ehlich's and Wojtas's block decomposition (Ehlich, Math. Z. 83 (1964) 123-132; Wojtas 1964), reproduced with the g_rs+g_st+g_tr argument in Browne-Egan-Hegarty-O Cathain, "A survey of the Hadamard maximal determinant problem", arXiv:2104.06756, §5, proof of Thm 17. The n ≡ 0 mod 4 case (our n=12: 0 within, 2 across) follows from the same one-line computation. Treat it as a standard observation, not a contribution. Using it as a pruning device in an exhaustive Gram search at even order also has precedent:
   - The order-22 maximal determinant was settled by Chasiotis-Kounias-Farmakis, Discrete Math. 341 (2018) 380-387, with a corrigendum in 342 (2019). That is an even-order (n ≡ 2 mod 4) Gram-type exhaustive argument. I could not read the full text, only the bibliographic records, so the details of their pruning are unconfirmed.
   - Orrick 2005 notes that even orders lack a canonical normalization, which is exactly the obstacle the two-class split works around.
4. **The decomposition/non-decomposition step.**
   - Backtracking decomposition: Orrick 2005; BOOZ 2011 §5.
   - Randomised decomposition: Brent-Orrick-Osborn-Zimmermann / Brent, arXiv:1112.4671.
   - Using SAT solvers for the non-RR^T certificate is, as far as I found, not in this specific literature. SAT for Hadamard/design existence is common in general (e.g. Bright-Kotsireas-Ganesh, which I did not search in depth). This is at most a methodological novelty and should not be claimed as a main contribution.
5. **Exhibiting the conjectured values (lower bounds)** is due to the Orrick-Solomon spectrum12.html page (2009) and Zivkovic's lower bounds (a_11 >= 739). Credit them for the realization half.

## 3. Assessment
- **Result:** no evidence anywhere that the 0-1 order-11 spectrum, A013588(11)=739 or A089472(11)=1623 has been proven. Every authoritative source up to Nov 2026 (OEIS, BOOZ, Brent-Osborn, Orrick's own 2010 MO answer, the 2021 survey, MO 2020/2026) treats it as open or conjectured. If verified, the result is NEW. It extends Orrick 2005 / BOOZ 2011 to the first even order handled by the Gram method rather than by exhaustive classification.
- **Easy corollary?** No. It does not follow from the order-13 result. The relation between orders is one-directional: bordering an order-11 0-1 matrix gives order-12 values, not the reverse. It also does not follow from Zivkovic's classification, which only reaches A_8 bordered to D_9.
- **Residual risk:**
  - A private or unpublished Orrick-Solomon computation (the site says spectra are "known up to n=11 and n=13", so none for 12 had been done as of 2010).
  - Non-arXiv venues I could not search: Google Scholar redirected (HTTP 302 / captcha), and T&F/Elsevier full texts were not accessible.
  - The Chasiotis et al. order-22 full text was not read.

## QUERIES RUN (all 2026-12-01)
1. curl OEIS text format: A013588, A089472, A003432, plus /history of A013588 and A089472, plus OEIS search "739 determinant".
2. WebSearch: "determinant spectrum 12x12 ±1 matrices proof Gram matrices even order" (extended)
3. WebSearch: "\"11 x 11\" OR \"11×11\" (0,1)-matrices determinants all values spectrum 739"
4. WebSearch: "Orrick \"spectrum of the determinant function\" order 12 conjecture verified"
5. WebSearch: "second largest determinant ±1 matrices Hadamard order \"n ≡ 0 mod 4\" values near maximal determinant"
6. WebSearch: "Ehlich 1964 \"n ≡ 2 mod 4\" Gram matrix block structure rows two classes inner products ≡ 2 mod 4 D-optimal"
7. WebSearch: "arxiv determinant spectrum (0,1)-matrices order 11 computer proof 2024 OR 2025 OR 2026" (extended)
8. arXiv API (export.arxiv.org, HTTPS worked this time; HTTP returned empty): au:Orrick; all:"determinant spectrum"; abs:determinant AND spectrum AND matrices AND binary; abs:"range of the determinant"; abs:"maximal determinant"; abs:"D-optimal" AND "order 12"; all:"determinants of binary matrices"; abs:"(0,1)-matrices" AND determinant; abs:"{0,1}-matrices" AND determinant; abs:"±1 matrices" AND determinant; abs:"Hadamard maximal determinant"; id_list abstracts for 2101.05420, 2608.22518, 2610.40679, 2104.01749, 1311.7250, 2611.27591, 2512.21060, 2611.08793, 2605.03691.
9. WebSearch: "Chasiotis Kounias Farmakis \"D-optimal saturated designs of order 22\" Gram matrix block structure"
10. WebSearch: "\"determinant\" \"±1 matrices\" OR \"(-1,1)-matrices\" \"order 12\" all possible values determinants classification"
11. WebSearch: "mathoverflow determinants of 11x11 binary matrices possible values gaps"
12. StackExchange API (mathoverflow) search/excerpts: "determinant spectrum", "determinants of 0-1 matrices", "values of determinants binary matrices", "Orrick determinant", "determinant 739"; then answer and question bodies for Q478263, Q320965, Q18547.
13. Semantic Scholar API: forward citations of arXiv:math/0401179, 1112.4160, math/0511636, 2006.04701. The first attempt was rate-limited (429); the retry succeeded.
14. WebSearch: "Orrick Solomon \"maxdet\" Hadamard maximal determinant website spectrum new location"
15. WebSearch: "github determinant spectrum binary matrices order 11 OR 12 Gram enumeration Hadamard \"spectrum\""
16. WebSearch: "Brent Osborn \"even order\" Gram matrices maximal determinant ±1 decomposition ..."
17. WebSearch: "AI solves determinant spectrum binary matrices 2026 OR 2025 \"0-1 matrices\" determinant values open problem computational"
18. WebSearch: "\"A013588\" 739 OR \"a(11)\""
19. WebSearch: "thesis determinants of (0,1) matrices order 11 enumeration Gram matrices \"determinant spectrum\""
20. WebSearch: "Živković (0,1) matrices classification order 9 OR 10 determinant values later work 2010..2026"
21. WebSearch: "\"D-optimal saturated designs of order 22\" abstract Discrete Mathematics 2018 maximal determinant proved"
22. zbMATH Open API: ti:determinant & ti:(0,1); ti:"determinant function"; au:Orrick, W*; ti:determinant & ti:spectrum & py:2010-2026; ti:"binary matrices" & ti:determinant (the last returned an error).
23. Google Scholar: "determinant spectrum" "order 12" matrices returned HTTP 302 (blocked). NOT ACCESSED.
24. Wikipedia raw: "Hadamard's maximal determinant problem" (no spectrum statement) and "List of mathematical discoveries made with artificial intelligence" (no relevant entry).
25. Full-text greps (pypdf): arXiv math/0401179, 1112.4160, math/0511141, 1208.3819, 2104.06756; Brent talk maxdet_cbr_10.pdf; CARMA 2015 student slides; Brent maxdet web page.

## SOURCES CHECKED
- https://oeis.org/A013588: a(11) still unverified ">= 739"; no 2023-2026 edits on this.
- https://oeis.org/A089472: a(11) >= 1623 is still a lower bound.
- https://oeis.org/A003432: no spectrum info.
- https://arxiv.org/abs/math/0401179 (Orrick 2005): odd-order method only; even orders lack canonical normalization; orders 9 and 11 spectra proven; constructive method "elsewhere" (never published).
- https://arxiv.org/abs/1112.4160 (BOOZ): order-13 spectrum; says spectra only known up to 11 before.
- https://arxiv.org/abs/1208.3819 (Brent-Osborn): Table 1 spectra for n <= 11 only.
- https://arxiv.org/abs/math/0511141 (Orrick, D-optimal enumeration): orders 21 and 26 via Gram/switching; Ehlich block form for n ≡ 2 mod 4; not about the spectrum.
- https://arxiv.org/abs/2104.06756 (2021 survey): §5 Thm 17 proof gives the classical two-class mod-4 block lemma (n ≡ 2 mod 4); no spectrum progress.
- https://maths-people.anu.edu.au/brent/maxdet/ : Brent's maxdet page; nothing on spectrum after 2016.
- https://maths-people.anu.edu.au/brent/pd/maxdet_cbr_10.pdf : 2010 talk on Gram decomposition; odd orders.
- https://carmamaths.org/pdf/summerstudents2015/joshua-presentation.pdf : student slides on Gram matrices of rectangular ±1 matrices; irrelevant.
- arXiv 2611.27591, 2610.40679, 2608.22518, 2512.21060, 2611.08793, 2605.03691, 2101.05420, 2104.01749, 1311.7250 (abstracts): none concerns the {0,1} spectrum.
- MathOverflow Q358385/A358430, Q18547 (Orrick 2010 answer), Q320965, Q478263 (2026 answer): no proof of the order-11 spectrum.
- Semantic Scholar citation lists of Orrick 2005, BOOZ, Zivkovic, Shah: no spectrum paper.
- zbMATH: Metropolis 1971, Craigen 1990, a 1975 paper "Possible absolute determinant values for square (0,1)-matrices useful in fractional replication" (pre-dates all known spectra, irrelevant), Orrick's bibliography up to 2011.
- Chasiotis-Kounias-Farmakis 2018 (DBLP/MaRDI records only; full text NOT accessed): even-order (22) maxdet via Gram-type argument; a precedent for even-order Gram search.
- Google Scholar: NOT accessible.

## NOTES
- In the write-up, phrase the novelty as follows: "first proof of the spectrum at an even order beyond the reach of exhaustive classification, using the Orrick/BOOZ Gram-candidate method adapted to even order via the classical two-parity-class congruence structure." Do not claim the parity lemma or the Gram strategy as new.
- Upgrading OEIS A089472 a(12) to exactly 4605 (from BOOZ Thm 5) is independent and already justified by the literature.
- Statement drift check: the claim matches the MO problem exactly (0-1 order 11 = ±1 order 12). It is a full resolution of the n=11 case of the source problem. Orders 13 and higher (0-1) remain open.
