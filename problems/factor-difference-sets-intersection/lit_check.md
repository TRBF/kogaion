# Literature check: factor-difference-sets-intersection (Erdős #885)

Date of check: 2026-11-27.

```
VERDICT: OPEN (confidence high for "k=5 open / general question open"; med on "no unpublished resolution")
CITATION(S):
  [ErRo97] P. Erdős, M. Rosenfeld, The factor-difference set of integers, Acta Arith. 79 (1997) 353-359. MR1450917, Zbl 0896.11008. doi:10.4064/aa-79-4-353-359
  [Ji99]   J. Jiménez-Urroz, A note on a conjecture of Erdős and Rosenfeld, J. Number Theory 78 (1999) 140-143. MR1706905, Zbl 0929.11006. doi:10.1006/jnth.1999.2407
  [Br19]   A. Bremner, On a problem of Erdős related to common factor differences, Int. J. Number Theory 15 (2019) 1059-1068. MR3955850, Zbl 1494.11031. doi:10.1142/s1793042119500581
  [Ro99]   M. Rosenfeld, Graceful matchings in finite fields, the factor-difference sets of integers, and integers of the form a^2+kb^2, DIMACS Ser. 49 (1999). Zbl 0973.11027 (survey of the problem)
  [DE13]   A. Dujella, C. Elsholtz, Sumsets being squares, Acta Math. Hungar. 141 (2013) 353-357 (cites ErRo97/Ji99; records the Caporaso-Harris-Mazur conditional bound)
  [Ch25]   A. Choudhry, Two sets of integers such that all elements of the sumset are perfect squares, arXiv:2508.07806 (Aug 2025)
  Guy, Unsolved Problems in Number Theory, 3rd ed., Problem D14 (A+B all squares; 4x4 example and Lagrange parametric 4x4)
WHAT REMAINS OPEN:
  - k=5: no five integers N1<...<N5 with 5 common factor differences are known.
  - The general question (all k). Note: conditionally on Bombieri-Lang the answer is NO for large k (see NOTES), so "yes for all k" is almost certainly false and a "yes" proof is out of reach; "no" is believed but unconditional proof is beyond current technology (needs uniform bounds for rational points on genus-5 curves independent of Jacobian rank).
BEST KNOWN BOUNDS/PARTIAL RESULTS:
  - k=2 [ErRo97]; moreover for every k there are k integers with >=2 common differences [ErRo97, per Zbl review]. Also: any fixed pair {a,b} lies in D(n) for only finitely many n; d_1(n) >= 2 n^{1/4}.
  - k=3 [Ji99]; in fact for every k there are k integers with >=3 common differences (Zbl review of Ji99).
  - k=4 [Br19]: infinitely many sets of four integers with four common differences (elliptic-curve/parametric construction).
  - Equivalent problem: case k <=> a (k+1) x k rational grid A+B with all sums squares (nondegenerate). Known grids: 4x4 (Guy D14, Lagrange 2-param family), (5,3),(4,4),(3,3) multi-param families [Ch25], 5x4 infinitely many [Br19]. NO 5x5 grid is known (Choudhry 2025 explicitly poses 5x5 as "much more challenging"), and k=5 needs a 6x5 grid, which contains a 5x5.
  - 2026 forum (all verified numerically by me where data available): see SOURCES.
QUERIES RUN: see section below.
SOURCES CHECKED: see section below.
NOTES: see section below.
```

## Exact statement (verified on site 2026-11-27)

"For integer n>=1 we define the factor difference set of n by D(n) = {|a-b| : n=ab}. Is it true that, for every k>=1, there exist integers N_1<...<N_k such that |∩_i D(N_i)| >= k?" Tags: number theory, divisors. Status: open. 0 proof claims, 4 comments, "Formalised statement? Yes" (google-deepmind/formal-conjectures `ErdosProblems/885.lean`, `research open`). Site remark: true for k=2 [ErRo97], k=3 [Ji99] (Jiménez-Urroz), k=4 [Br19] (Bremner). Posting new comments is currently suspended on the thread.

Origin (Zbl 0896.11008 review): the conjecture arose from trying to place n points in the plane with n^2/3 odd integer distances (now known). The review also says ErRo97 show "the number 4 above cannot be increased using a similar method" (that is about small differences of a(a+1)...(a+7), not about k).

## Site comments (forum thread /forum/thread/885), chronological

1. sammausberg, 19 Apr 2026 (AI-assisted, Lean via Aristotle): (i) Y(756000,15971200,45130176) ⊇ {330,870,2445,4155,10482}, so |Y(a,b,c)|>=5 where Y = {z : z^2+a, z^2+b, z^2+c all squares} (a 4x5 grid: rows 0,a,b,c). (ii) D(79200)∩D(227205)∩D(1258560) = {36,468,692,1028}. I verified both. NOTE: {0,79200,227205,1258560} is exactly the B-set of Guy's classical 4x4 example in UPINT D14 (A = {18²,234²,346²,514²}; differences are 2·18, 2·234, 2·346, 2·514). So (ii) is a reformulation of a known 4x4 grid, not new.
2. Thomas Bloom, 19 Apr 2026: asks for a summary; restates (ii) with a typo "1029" (should be 1028).
3. Aleksanndr_NFA, 23 Sep 2026 (AI disclosure: Claude-written search code): states the reformulation d∈D(N) ⇔ 4N+d² is a square, so case k ⇔ (k+1)×k rational sumset-of-squares grid (k=5 needs (6,5)); genus-1 curve y²=t⁴+(2A−4B)t²+A² parametrizing rows for 3 fixed columns; search over 8410 primitive triples d_j<=40 (bounded heights) found many k=4 configs and NO five numbers sharing four differences. Smallest k=4 example: N = 515504, 3542528, 6010004, 19523504, common diffs 872, 4328, 5003, 11672 (verified by me). Lean PR formal-conjectures #6509 ("prove k_eq_4 with an explicit witness", by Sanexxxx777) was CLOSED unmerged on 2026-09-23.
4. yichengpan (Yicheng Pan), 29 Sep 2026: (a) new explicit 5x4 grid A={202720644, 827712900, 1476864900, 494706564, 80729856900}, B={0, 358400700, 1398239500, 17139008700} (verified all 20 sums square; converts to a k=4 instance N=291985920, 624992256, 1274144256, 80527136256 with d=28476, 47376, 80024, 263376, verified), not affinely equivalent to the Guy/Mausberg packet; exhaustive: no 5th column extends it. (b) From Choudhry's 5x3 family specialized to one parameter m, extending to a 4th shift requires F2(m), F4(m) (deg 8) both squares: genus-13 fiber product; search over |p|,q<=20000 found only m=-8/19 nondegenerate. (c) Rational extension models: 36 genus-3 hyperelliptic curves, Jacobian ranks above genus so Chabauty fails; 2nd paper: genus-3 lift curve with split Jacobian, ranks 12 and 16; genus-9 cover with total rank 29. Explicitly "Erdős #885 at k=5 remains open." Repo github.com/zoahdev/erdos885-square-sum returns HTTP 404 (user zoahdev not found) as of today, so the PDFs/scripts could NOT be checked; only the explicit grid was verified by me.

None of the comments claims k=5. AI-assisted attempts (Aristotle/Lean, Claude-run searches) produced only k<=4 data and negative bounded searches.

## Literature / forward citations (OpenAlex "cites", zbMATH)

Citing ErRo97 (12 per OpenAlex): Ji99; DE13; Chan 2014/2015/2018 (divisors near sqrt n; not about #885); Bremner 2019; Choi-Lam-Tarnu 2020 (divisibility sequences); Gabdullin 2023; Letendre 2025 (divisors in short intervals); Golfieri-Schvöllner arXiv:2611.11574 (Nov 2026, "Δ-property": D(n)^+ not sum-free; tangential); Schvöllner arXiv:2611.14803 (Nov 2026, rational Δ-triples on elliptic curves; tangential); Yang Shi-chun 2005 (J. Aba Teachers College, Chinese, not accessed; title "A note on a conjecture made by Erdős and Rosenfeld", 0 citations, not on the site).
Citing Br19: only the two Schvöllner 2026 papers (tangential). Citing Ji99: DE13, Br19, Schvöllner 2026.
Citing Choudhry 2508.07806: none. Choudhry's paper does not cite Bremner 2019 and says no (5,4) is published, which is wrong (Br19 is a (5,4) construction in disguise).
Sumsets-in-squares line: Gyarmati 2001 (min(|A|,|B|)=O(log N) for A+B ⊂ squares∩[1,N]); Alon-Angel-Benjamini-Lubetzky 2012; DE13; Elsholtz-Wurzinger 2024 (QJM, trade-off bounds); Bremner-Elsholtz-Ulas 2026 (Hilbert cubes, Math. Comp.). None gives a 5x5 or 6x5 grid.

## NOTES (affecting tractability / statement)

1. Conditional NO for large k. Fix any 4 distinct rows a_1..a_4. Columns b with all a_i+b squares are x-coordinates of rational points on the curve y_i² = x + a_i (i=1..4), a smooth complete intersection of three quadrics in P⁴, genus 5. DE13 records (attributing to Alon et al.) that by Caporaso-Harris-Mazur, under Bombieri-Lang, |B| is uniformly bounded once |A|>=4. Hence under Bombieri-Lang, (k+1)×k grids fail for k > B(5): the answer to #885 is conditionally NO. This observation is NOT on the erdosproblems page or in its comments. Unconditionally, uniform Mordell bounds (Dimitrov-Gao-Habegger, Kühne) depend on the Jacobian rank, so they do not give "no".
2. Therefore a full solution would consist of either (a) an unconditional proof of "no" (requires showing some fixed k has no (k+1)×k square grid: essentially beyond current methods), or (b) a "yes" proof, which would contradict Bombieri-Lang: not realistic. The realistic target is the single next case k=5: exhibit one 6x5 rational grid with all 30 sums squares (non-degenerate: distinct rows, distinct columns, positivity after shift). This strictly contains a 5x5 grid, itself an open problem in the Guy D14 / Choudhry 2025 line.
3. Heuristics are against k=5 being easy: for a fixed 5x4 grid, a 5th column is a rational point on a genus-17 curve (5 rows: complete intersection of 4 quadrics in P^5), and a 6th row likewise; dedicated searches (Aleksanndr_NFA, Pan) found nothing; Pan's analysis shows Chabauty fails on natural models.
4. Statement subtlety: D(n) as written includes 0 when n is a square (a=b), and the Lean formalization also counts 0. Using 0 for k=5 would need 5 squares N_i with 4 nonzero common differences; in grid terms this is still a 6x5 grid (with 0 in both A and B), so no loophole. Whether ErRo97 intended 0 ∈ D(n) not checked (paper paywalled).
5. Not accessed (paywall/blocked): full texts of ErRo97, Ji99, Br19, Ro99, Yang 2005. Statements of their results taken from zbMATH reviews and Bremner's abstract. WebSearch quota was exhausted (0 general web searches available), so Google/Google Scholar full-text searches were NOT run; coverage relied on APIs below.

## QUERIES RUN (all 2026-11-27)
- WebSearch x4 ("factor-difference set" Erdős Rosenfeld; Bremner factor-difference 2019; Choudhry 2508.07806; Erdős problem 885 k=5): all refused, session quota exhausted.
- curl erdosproblems.com/885 and /forum/thread/885 (full text incl. 4 comments); /bibs/ErRo97, Ji99, Br19.
- arXiv export API (several queries): no response (endpoint not reachable); arxiv.org/abs pages fetched directly for 2508.07806, 2611.11574, 2611.14803, 2503.12146; arxiv.org/pdf/2508.07806 full text.
- Crossref: "factor-difference set of integers"; "Bremner factor difference sets".
- OpenAlex: works citing ErRo97, Br19, Ji99, Choudhry 2508.07806, DE13; searches "common factor differences Erdos", "note on a conjecture of Erdos and Rosenfeld", "problem of Erdos related to common factor differences"; abstracts of DE13, Elsholtz-Wurzinger 2024, Br19, Bremner-Elsholtz-Ulas 2026.
- zbMATH Open: search "factor-difference"; reviews of 0896.11008, 1494.11031, 0929.11006, 0973.11027.
- EuDML search: HTTP 500.
- Elsevier full text of Ji99: blocked (not attempted further).
- Dujella homepage: DE13 PDF (read in full).
- GitHub: formal-conjectures 885.lean (read), PR #6509 (closed unmerged), SamMausberg/lean-formalizations (exists), zoahdev/erdos885-square-sum (404).
- OEIS: "factor-difference" (A368312 rows of factor differences, A368571 count of M with both n,k as factor differences, A368103); "Erdos Rosenfeld". None encodes k-fold common intersections.
- MathOverflow (StackExchange API): "factor-difference", "factor difference set", "sums squares two sets all sums squares", "Erdos Rosenfeld": nothing on #885.
- Local verification (python): Mausberg intersection {36,468,692,1028}; Mausberg Y-claim; Aleksanndr k=4 example; Pan 5x4 grid and its k=4 conversion. All TRUE.

## SOURCES CHECKED
- https://www.erdosproblems.com/885 : open, k<=4 known, 0 proof claims.
- https://www.erdosproblems.com/forum/thread/885 : 4 comments summarized above; no k=5.
- Zbl 0896.11008 review (ErRo97): conjecture, k=2, "for each k, k integers with >=2 common".
- Zbl 0929.11006 (Ji99): for every k, k integers with >=3 common differences.
- Zbl 1494.11031 / Br19 abstract: k=4, infinitely many quadruples.
- Zbl 0973.11027 (Rosenfeld 1999 survey): discusses the problem; no new k.
- DE13 PDF: Bombieri-Lang ⇒ |B| uniformly bounded for |A|>=4 (CHM); cites ErRo97/Ji99.
- arXiv:2508.07806 (Choudhry): (3,3),(5,3),(4,4) families; 5x4 and 5x5 posed as open; unaware of Br19.
- arXiv:2611.11574, 2611.14803 (Schvöllner et al.): Δ-property of D(n); do not address #885.
- Elsholtz-Wurzinger 2024 QJM: upper bounds in log N; irrelevant to fixed k.
- formal-conjectures 885.lean: research open; PR #6509 closed.
- github.com/zoahdev/erdos885-square-sum: 404, could not verify Pan's papers/scripts.
