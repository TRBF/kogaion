# Lit check: guy-c8-distinct-subset-sums-a11 (date of check: 2026-11-27)

```
VERDICT: OPEN (confidence med-high)
```
The exact value of a(11) = A276661(11) (least max element of an 11-element distinct-subset-sum set) is
not determined anywhere I could find as of 2026-11-27. OEIS A276661 (last edited Nov 19 2026, rev #106)
lists terms only through a(10)=309, has keyword "more", and A201052 (Bakkaoui, Sep 08 2026) explicitly states
"the exact value of A276661(11) is unknown". Notik (arXiv:2611.17360, Oct 28 2026) states exact values are
known for n <= 10 only and lists "push certified computation to n = 9" as open (i.e. even certified
n=9,10 is missing).

## CITATION(S)
- OEIS A276661 (rev #106, Nov 19 2026): data 0,1,2,4,7,13,24,44,84,161,309; a(11) <= 594 (Branicky, Jan 24 2026, Conway–Guy set); a(12) <= 1157, a(13) <= 2249 (Popov/Branicky); a(14..20) upper bounds (Z. Sharp, Oct 20 2026); a(n) >= A001405(n) (DFX).
- OEIS A201052 comment (H. Bakkaoui, Sep 08 2026): a(n)=10 for 309<=n<=461; a(462) first undetermined; A276661(11) unknown, <= 594.
- OEIS A005318 (Conway–Guy seq: ...,309,594,1164,...), A096858 row 11 = {285,433,510,550,570,581,587,590,592,593,594}.
- S. Costa, S. Della Fiore, "A bandwidth refinement of the Erdős distinct subset sums bound", arXiv:2609.27941 (Aug 22 2026): f(n) >= H_n := sum_{j=0}^{n-1} C(j, floor(j/2)) (Harper hypercube bandwidth). H_11 = 526.
- A. Hasratyan, M. Ruszinkó, arXiv:2610.32580 (Oct 23 2026): a_n >= 2 C(n-1, floor((n-1)/2)); n=11 gives 504 (weaker than 526).
- Q. Dubroff, J. Fox, M. W. Xu, SIAM J. Discrete Math 35 (2021) 322-324: f(n) >= C(n, floor(n/2)); n=11 gives 462.
- E. Notik, arXiv:2611.17360 (Oct 28 2026): real relaxation f_R(n) <= f_Z(n); f_R(n)=f_Z(n) for n<=8 via certified B&B with dual certificates; notes Bohman's sets first beat Conway–Guy at n=12 (1159 < 1164); n=9 certified computation infeasible with current relaxations (est. 7e9–6e10 nodes per target).
- P. W. Dyson, github.com/pwdyson/erdos_1 (Oct 2025): a(10)=309, unique optimum = Conway–Guy set; unrefereed, no certificate.
- W. F. Lunnon, Math. Comp. 50 (1988) 297-320: a(n) for n<=8 by backtracking.
- J. P. Grossman (credited by OEIS) / P. Borwein & M. J. Mossinghoff, Math. Comp. 72 (2003) 787-800: a(9)=161.
- T. Bohman, PAMS 124 (1996) 3627-3636 (Conway–Guy sets are sum-distinct); Bohman, EJC 5 (1998) R3 (improved construction, first beats CG at n=12).

## WHAT REMAINS OPEN
Determine a(11) in [526, 594]. Equivalently: is there an 11-element sum-distinct subset of {1,...,593}? If not, a(11)=594
(and likely Conway–Guy set is the unique optimum, as at n=9,10). No construction (Conway–Guy, Bohman families I/II,
Lunnon generalizations, Popov's Motzkin-greedy seeds, Sharp's sets) beats 594 at n=11 — all known improvements start at n=12.

## BEST KNOWN BOUNDS (n = 11)
  **526 <= a(11) <= 594**
- Lower 526: Costa–Della Fiore H_11 = 1+1+2+3+6+10+20+35+70+126+252 = 526 (arXiv:2609.27941, 2026). [Not stated numerically in the paper for n=11; computed here from their Theorem 1.1. Sanity: H_9=148<=161, H_10=274<=309.]
  Earlier: 504 (Hasratyan–Ruszinkó 2026), 462 (DFX 2021; quoted in OEIS A201052), 310 (trivial monotonicity a(11)>a(10)).
- Upper 594: Conway–Guy set {285,433,510,550,570,581,587,590,592,593,594} (Conway–Guy 1969; validity Bohman 1996; recorded in OEIS by Branicky Jan 2026).

## Computational history for n <= 10 (method that would extend to n = 11)
- n<=8: Lunnon 1988, backtracking with "impasse avoidance" pruning (Math. Comp.).
- n=9: J. P. Grossman (unpublished, credited in OEIS); also Borwein–Mossinghoff 2003 (Math. Comp. 72) via Newman-polynomial / prescribed-vanishing approach.
- n=10: P. W. Dyson, Sep–Oct 2025: plain C++ forward DFS over increasing elements 1..309, subset sums as std::bitset (shift-OR insert, AND collision test), sums only checked below a threshold (832–1024) with false positives post-filtered, precomputed per-position upper bounds, split by first two elements; ~2.5 weeks on 17 commodity PCs; independently re-run "backwards" (~4 weeks) for confirmation. Unique optimum = CG set.
- Extending to n=11 with Dyson's method: range grows ~1.9x and depth +1; expect roughly 2-3 orders of magnitude more work unless stronger pruning is added (e.g. H_n/bandwidth bound applied to prefixes, a_{n-1} bounds from Hasratyan–Ruszinkó, the DFX/variance bound on suffixes, symmetric search from the top end where gaps of the CG structure force tight constraints, GPU bitset DFS). A GitHub project "doublegate/erdos1" (Rust+CUDA exact branch-and-bound + 3^(n/2) GPU meet-in-the-middle verifier) was indexed by search engines describing itself as targeting A276661, but the repo now returns 404; search snippet said "for n >= 11 the best known sets are still the Conway–Guy u_n values". No claimed result for a(11).

## QUERIES RUN (all 2026-11-27)
1. curl oeis.org text format: id:A276661, id:A005318, id:A201052, id:A096858
2. curl oeis.org/history?seq=A276661 (revisions #97–#106)
3. GitHub raw/API: pwdyson/erdos_1 README + docs/how_the_code_works.md + repo metadata
4. WebFetch erdosproblems.com/1 -> HTTP 403 (could not access directly)
5. GitHub raw: teorth/erdosproblems README + data/problems.yaml (entry 1)
6. WebSearch: distinct subset sums "a(11)" OR "n=11" exhaustive search 594 Conway-Guy 2026
7. WebSearch: Notik "Positive Dual Certificates" separated subset sums Conway-Guy arXiv 2611.17360
8. WebFetch arxiv.org/abs/2611.17360 ; full PDF pdftotext + grep
9. GitHub API + raw README: doublegate/erdos1 (404), popov-lab/subset-sum-distinct-problem
10. WebSearch: doublegate erdos1 Rust CUDA branch-and-bound distinct subset sums A276661
11. WebSearch: "distinct subset sums" a(11) lower bound exhaustive "n = 11" Erdős problem 1 computation
12. WebSearch: Grossman a(9)=161 distinct subset sums computation Lunnon n=9
13. arXiv 2609.27941 abs + PDF full text
14. arXiv 2610.32580 abs + PDF full text
15. GitHub repo search API: "erdos1 subset", "distinct subset sums"
16. WebSearch: Erdős problem #1 disproved 2026 distinct subset sums GPT 2^n o(2^n) construction
17. WebSearch: Lunnon 1988 "Integer sets with distinct subset-sums" computation n=8 method backtrack
18. WebFetch arxiv.org/abs/2609.25050
19. WebSearch: "A276661" 11th term OR "a(11)" distinct subset sums search 2026
20. WebSearch: mathoverflow smallest largest element 11 elements distinct subset sums 594 optimal
21. Semantic Scholar forward citations: DFX (arXiv:2006.12988; API returned nothing), Lunnon 1988, Bohman 1996 (years >= 2025)
22. arXiv API listing: all:"distinct subset sums" (sorted by date, 30), all:"sum-distinct" (15)

## SOURCES CHECKED
- https://oeis.org/A276661 — terms through a(10)=309 only; keyword "more"; a(11)<=594 only; rev #106 Nov 19 2026.
- https://oeis.org/history?seq=A276661 — recent edits (Oct–Nov 2026) are links/upper bounds for n>=14; nothing on a(11).
- https://oeis.org/A201052 — Sep 2026 comment: A276661(11) unknown; a(462) first undetermined term.
- https://oeis.org/A005318, https://oeis.org/A096858 — CG sequence / sets; row 11 max 594.
- https://github.com/pwdyson/erdos_1 — a(10)=309 method (bitset DFS, 17 PCs, 2.5 wks); last push Oct 2025; no n=11 work.
- https://github.com/popov-lab/subset-sum-distinct-problem — Motzkin-greedy seed (2,1) beats CG for n=12..18 only.
- https://github.com/doublegate/erdos1 — 404 now; only search snippet available; no a(11) claim seen.
- https://github.com/teorth/erdosproblems — Problem #1 status "disproved (Lean)" (asymptotic c*2^n question), links A276661. Irrelevant to exact a(11).
- https://www.erdosproblems.com/1 — 403, not accessed directly.
- arXiv:2611.17360 (Notik) — exact values known n<=10; a(10) unrefereed/uncertified; certified real-relaxation only to n=8; conjecture f_R(n) >= H_n+1.
- arXiv:2609.27941 (Costa–Della Fiore) — f(n) >= H_n; gives 526 for n=11.
- arXiv:2610.32580 (Hasratyan–Ruszinkó) — a_n >= 2C(n-1,floor((n-1)/2)) = 504 at n=11; mentions claimed 2026 disproof of Erdős #1 by "GPT-6 Astra".
- arXiv:2609.25050 — actually "FrontierMath Erdős" benchmark (a search summary misattributed a disproof to it); not relevant.
- arXiv:2610.26970, 2510.06032, 2601.07068, 2502.19182, 2208.12182, 2308.03748 — variants/higher-dim/asymptotic; none give a(11).
- github.com/Chth1z/math-erdos1-dissociated-sets — effective form of 2026 asymptotic disproof; repo description only, asymptotic.
- Semantic Scholar forward citations of Lunnon 1988 / Bohman 1996 (2025+) — only Notik, greedy dissociated sets, AR-labeling, rainbow subdivisions; none on a(11).

## NOTES
- Erdős #1 (asymptotic, a_n >= c 2^n) is reported disproved in 2026 (AI-assisted, Lean-formalized). This is irrelevant to the finite question a(11) — asymptotic constructions do not beat CG at n=11; all known sub-CG sets begin at n=12.
- a(10)=309 rests on one unrefereed (but double-run) computation; a(9) on Grossman/Borwein–Mossinghoff. An a(11) search should also re-verify n=10 as a sanity test.
- Statement in statement.md matches OEIS exactly. Scout's claims verified (a(11)<=594; a(12)<=1157; a(13)<=2249; Sharp n=14..20).
- The likely answer is a(11)=594 (CG optimal at all n<=10, and Bohman/Lunnon improvements start at n=12), so the task is really an exhaustive non-existence proof on [1,593] — tractable but needs significantly better pruning than Dyson's n=10 code or GPU scale. Rigorous lower-bound gap to close: 526..593.
- Confidence "med-high" rather than "high": erdosproblems.com page and the doublegate repo could not be read directly; forward-citation API for DFX returned nothing.
