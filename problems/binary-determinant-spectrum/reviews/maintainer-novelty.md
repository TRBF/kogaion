# PR #2 novelty re-check: binary-determinant-spectrum (2026-12-01, independent reviewer)

VERDICT: OPEN+NEW (confidence med-high). As of 2026-12-01 the 0-1 order-11 (= +-1 order-12) spectrum, and with it A013588(11)=739 and A089472(11)=1623, has NOT been proven anywhere I could find. If PR #2's computation is correct, the result is new. The method is a routine transplant of a known method plus a classical lemma. The ledger status should be PARTIAL (one case of an all-n question), not KNOWN_RESULT.

## CONVENTION CLARIFICATION (Q3, decisive)
- BOOZ 2011 (arXiv:1112.4160v1, §8, Theorem 5) proves the spectrum for **+-1 order 13**, normalized |det R_13|/2^12. That is **0-1 order 12**, with first gap 2173 = A013588(12) and 130 values in [2174, 3645].
- BOOZ §8 explicitly says "the spectrum is known for n <= 11 and (given here for the first time) for n = 13 ... conjectured spectra for n = 12 and 14 <= n <= 17". This is +-1 indexing.
- So BOOZ did **NOT** settle +-1 order 12 / 0-1 order 11. The main-branch ledger line "Order 12 solved (BOOZ 2011)" uses 0-1 indexing and is correct, but it is ambiguous as written. Better wording: "0-1 order 12 (+-1 order 13) solved by BOOZ".
- Orrick 2005 (math/0401179 §6) proved +-1 orders 9 and 11, i.e. 0-1 orders 8 and 10. §2 says: "even orders ... require a somewhat different approach, owing primarily to the absence of a canonical normalization ... we will describe an algorithm that works for odd orders generally."
- Even +-1 orders 8 and 10 (0-1 orders 7 and 9) are known by exhaustive classification (Metropolis 1971; Zivkovic 2006), not by the Gram method.

## CITATION(S)
- Orrick, Metrika 62 (2005), arXiv:math/0401179: §6, spectra for +-1 orders 9 and 11. Odd orders only.
- Brent-Orrick-Osborn-Zimmermann, arXiv:1112.4160 (2011): §8 Thm 5, +-1 order 13. It explicitly lists order 12 as conjectural.
- Orrick-Solomon, spectrum12.html (Wayback snapshot 2020-01-17, the last 200 capture): "Conjectured spectrum for n=12". The list matches PR Theorem 1 exactly; I compared it by eye.
- Orrick-Solomon, spectrum.html (Wayback 2020-02-15): "known up to size n=11 and for n=13". All post-2022 captures are 301/302 redirects.
- Zivkovic, LAA 414 (2006), arXiv:math/0511636: exhaustive approach for 0-1 orders up to 9, and the lower bound a(11) >= 739.

## WHAT REMAINS OPEN (after PR, if correct)
- Spectra for 0-1 orders >= 13 (+-1 orders >= 14). The question as posed is for all n.
- The PR settles exactly one case. PARTIAL is the right ledger status.

## BEST KNOWN PRIOR RESULTS
- Exact spectra: 0-1 orders <= 10 and 0-1 order 12 (BOOZ).
- Asymptotic contiguous ranges: Paseman (Fibonacci); Shah, LAA 645 (2022), 2^n/(201n); Shitov 2025 (ResearchGate), exp(0.5 n ln n - O(n ln ln n)).
- None of these touches finite order 11.

## Q2: AI pipelines and GitHub (prior-claim check)
I found two relevant repos. **Neither proves the result.**

1. **Siddhartha-Mahajan/spectrum_det** (github.com). Created 2026-05-12; last push 2026-05-20, commit 4216fb57 "Add spectrum follow-up sprints".
   - An agentic-sprint repo whose explicit target is S_12 (+-1 order 12) = this problem.
   - README (2026-05-12/20): "The target problem is still open here: S_12 is not proved." It records "Sprint 9 ... produced exact verified witnesses for all 812 values in the archived conjectural spectrum." That is only the lower-bound half, already known from Orrick-Solomon.
   - It says "The best current next step for n = 12 is exclusion/certificate architecture for the 647 conjectured missing positive values". That is not done.
   - Its order-13 BOOZ Gram reproduction undercounted: 2626 classes vs BOOZ's 8321.
   - The PR's novelty_check.md MISSED this repo. It does not predate the result, but it should be cited as a prior unsuccessful public attempt. It also supplies an independent 812-witness set for cross-checking.
2. **lefttosolve2/open-math-agents** (LeftToSolve registry, created 2026-11-25).
   - statements/oeis-a013588.lean (credit @Dugongue, via PR #11907 on the GuillaumeBAUD-coder fork) formalizes a DIFFERENT conjecture: maxdet(n) > a(n) for n >= 7. It ends in `sorry`.
   - No proofs/ or reductions/ file for a013588. No spectrum entry. Checked the HEAD tree file listing, 73,439 files.
   - It does not affect novelty. Note that this repo auto-ingests OEIS conjectures, so it should be re-checked if the PR is published.
- GitHub repo search returned nothing for "A013588", "A089472", "determinant spectrum", "Orrick Solomon spectrum", "binary determinant spectrum", "739 determinant" or "maxdet spectrum". GitHub code search hits were OEIS mirrors (joeis, loda, OEIS-Spider, OEIS-Python), BohemianMatrices, TRBF/kogaion itself, and the two repos above.

## Q3: Is the even-order Gram adaptation already in the literature?
- **Ingredients are known; the application to the spectrum at an even order is not.**
- The parity-class congruence (Gram entries ≡ n mod 4 within a weight-parity class and ≡ n+2 mod 4 across classes) is classical: Ehlich 1964 and Wojtas 1964 for n ≡ 2 mod 4, surveyed in arXiv:2104.06756.
- Even-order Gram-type exhaustive arguments exist for MAXDET at n ≡ 2 mod 4 (e.g. Chasiotis-Kounias-Farmakis 2018, order 22). I did not read their full text.
- I found no paper that uses Gram-candidate enumeration for a SPECTRUM at an even order, or for any problem at n ≡ 0 mod 4. That case is moot for maxdet because of Hadamard matrices.
- So the "even-order adaptation" is an unremarkable engineering step, not a new method, and should not be claimed as one. The PR writeup's §"Credit and novelty" already says this.
- Not an easy corollary of any known theorem. Bordering goes 11 -> 12 (in 0-1 order), not 12 -> 11, so BOOZ order 13 (+-1) gives no information on order 12 (+-1).

## Q4: Notability and status
- N=2 (modest) is fair. The problem is explicitly listed as open:
  - Paseman MO big-list (2020).
  - OEIS A013588 is tagged "hard, more", with the comment "first term needing verification is a(11) >= 739". It has no pending draft edits as of 2026-12-01, and its last edit was Jul 2025.
  - OEIS A089472 lists "a(11) >= 1623". Its last edit (Feb 2026) was a global name edit.
  - Orrick's own spectrum page lists it as conjectural.
- It is a niche finite computation. It settles one case of an infinite family, with no new theory.
- Status PARTIAL is correct. It is not KNOWN_RESULT.
- The verification burden is the real issue (completeness of the enumeration). That is outside this check.
- Plausibility flag for the verifiers, not a novelty issue: the PR reports about 1 minute wall time and 392,206 candidates at T=739. The main-branch lit_check estimated 1e12-1e13 classes, and the spectrum_det repo treated the problem as hard. The PR's explanation is that every cross-class entry is at least 2 in absolute value, which crushes det G; the mixed case of 6+6 is very constrained. That is plausible, and the order-8/10 reproduction is a good control. Still, completeness of the a=0 class (all rows in one parity class, entries in {0, ±4, ±8}) deserves specific scrutiny.

## QUERIES RUN (all 2026-12-01)
1. curl OEIS text: A013588, A089472, A003432. curl OEIS /history and /draft for A013588 and A089472.
2. curl arXiv PDF 1112.4160, then pdftotext and grep spectrum/order-12. Read §8.
3. curl arXiv PDF math/0401179, then grep "even"/spectrum. Read §2 and the conclusion.
4. Wayback CDX for indiana.edu/~maxdet/spectrum.html and spectrum12.html. Fetched the 2020 snapshots of both.
5. gh search repos: A013588; A089472; spectrum12; "determinant spectrum"; "Orrick Solomon spectrum"; "binary determinant spectrum"; "0-1 matrix determinant spectrum"; "739 determinant"; "maxdet spectrum".
6. gh search code: A013588; A089472; spectrum12.html; maxdet/spectrum; "Orrick Solomon"; "determinant spectrum"; "Gram candidates"; binary-determinant-spectrum; "740..765"; "[740, 765]".
7. gh api metadata and commits of Siddhartha-Mahajan/spectrum_det and lefttosolve2/open-math-agents. git clone of spectrum_det (README, problem.md, notes.md, sprint list). Sparse clone of open-math-agents (statement file, tree grep).
8. WebSearch: determinant spectrum 12x12 ±1 matrices proved 739 "11 x 11" 0-1 matrices.
9. WebSearch: "A013588" 739 proof 2026.
10. WebSearch: "spectrum of the determinant" "order 12" {-1,1} matrices Gram even order arXiv.
11. WebSearch: open-math-agents oeis-a013588 solved.
12. WebSearch: Zivkovic "Classification of small (0,1) matrices" cited by determinant spectrum order 11.
13. WebSearch: mathoverflow determinants of 11x11 0-1 matrices which values occur.
14. WebSearch: "determinant spectrum" OR "spectrum of the determinant function" binary matrices 2025 OR 2026 new results.
15. WebSearch: site:mathoverflow.net determinant values (0,1) matrices gaps spectrum Orrick n=11.
16. WebSearch: "12 x 12" OR "12×12" "±1" matrices determinant values all possible spectrum computed exhaustive Gram SAT.
17. Semantic Scholar API forward citations: 1112.4160 (9), math/0401179 (about 33), math/0511636 (about 23). The query for 2006.04701 hit 429 (rate limited).
18. arXiv PDFs of the 2026 citers 2608.22518, 2611.27591 and 2610.40679, grepped for spectrum/739.
19. StackExchange API (MathOverflow): excerpts search for "determinant spectrum", "Orrick spectrum", "determinants of 0-1 matrices" and "A013588". Also the comments on answer 358430.
20. arXiv API: all:"determinant spectrum"; title search for determinant+binary/0-1/±1; au:Orrick_W.
NOT accessed: Google Scholar (not attempted; previous checkers report captcha). WebFetch of PR #11907 page (HTTP 500), so I used the repo tree instead. zbMATH (not re-run; the 2026-11-27 lit check covered it).

## SOURCES CHECKED
- https://oeis.org/A013588: a(11) unverified (>= 739). #52, Jul 10 2025. No pending drafts.
- https://oeis.org/A089472: a(11) >= 1623. #26, Feb 19 2026 (global edit). No pending drafts.
- https://oeis.org/A003432: maxdet only. #126, Oct 30 2026. No spectrum news.
- https://arxiv.org/abs/1112.4160: proves +-1 order 13 (= 0-1 order 12). Order 12 (+-1) listed as conjectural.
- https://arxiv.org/abs/math/0401179: +-1 orders 9 and 11 only. Even orders explicitly excluded.
- https://web.archive.org/web/20200117114205/http://www.indiana.edu/~maxdet/spectrum12.html: conjectured list. Identical to PR Thm 1.
- https://web.archive.org/web/20200215015425/http://www.indiana.edu/~maxdet/spectrum.html: "known up to n=11 and for n=13".
- https://github.com/Siddhartha-Mahajan/spectrum_det: May 2026 AI-agentic attempt at S_12. Witnesses only. States the problem is still open. Missed by the PR's novelty_check.
- https://github.com/lefttosolve2/open-math-agents (statements/oeis-a013588.lean): different conjecture (majorization). `sorry`. No proof.
- https://github.com/GuillaumeBAUD-coder/open-math-agents/pull/11907: could not be fetched (HTTP 500 / 503). Its content is identified via search snippet and the merged file.
- https://arxiv.org/abs/2608.22518, 2611.27591, 2610.40679: 2026 citers. No spectrum content.
- MathOverflow answer 358430 comments: only Shah's asymptotic result (2020).
- https://www.tandfonline.com/doi/full/10.1080/27684830.2022.2088079 (Sfyrakis 2022): seen in search results only. Per the earlier lit check it covers algorithms for n = 7, 8 only.

## NOTES
- Comparison with the PR's own novelty_check.md (read last): we agree on the verdict (NEW, med-high), on the conventions, and on the method being known ingredients. Its main omission is the Siddhartha-Mahajan/spectrum_det repo (May 2026). Its claims that Orrick's 2010 MO answer (Q18547) says "D_n really only known for n<=10 and n=12" and that Brent-Osborn 1208.3819 has a spectrum table were not independently re-verified by me. Both are consistent with everything I saw.
- The side remark that A089472(12) = 4605 is exact (from BOOZ Thm 5) is correct and is a free OEIS correction.
