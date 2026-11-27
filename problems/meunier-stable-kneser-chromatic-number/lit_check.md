# Lit check: Meunier's s-stable Kneser conjecture (AimPL Albertson 8.1)
Date: 2026-11-27

VERDICT: PARTIALLY SOLVED (the full conjecture is still OPEN, confidence high; specific open cases listed below)

CITATION(S):
- F. Meunier, "The chromatic number of almost stable Kneser hypergraphs", JCTA 118 (2011); arXiv:0912.4748. States the conjecture and proves the case n = sk+1.
- J. Jonsson, "On the chromatic number of generalized stable Kneser graphs", unpublished manuscript (2012). Formerly at people.kth.se/~jakobj/doc/submitted/stablekneser.pdf; that link is dead, but I retrieved it from the Wayback snapshot of 2025-04-01. NOT REFEREED.
- P.-A. Chen, "On the multichromatic number of s-stable Kneser graphs", J. Graph Theory 79(3) (2015) 233-248. Proves every even s, all n >= sk.
- Daneshpajouh, Meunier, Mizrahi, "Colorings of complements of line graphs", arXiv:2003.08255 (JGT 2021). Proves k = 2, all n >= 2s.
- W.-C. Chen, A. Parker, S. Zerbib, "The chromatic number of 3-stable Kneser graphs", arXiv:2607.12912 (14 Jul 2026). Thm 1.5: s=3, k>=4, n >= k^3+3k^2. Thm 1.6: s=3, k=3, all n >= 9 (n = 9..14 done by CaDiCaL SAT).

Normalisation: n - sk + s = n - s(k-1). The AimPL wording "n > sk" excludes the trivial case n = sk. The AimPL note "Lovasz proved chi(KG_1(n,k)) = n-2k+2" does not match the formula, which gives n-k+1 at s=1. The conjecture is only intended for s >= 2.

## Status of the conjecture

| Case | Status |
|---|---|
| s=2 | Schrijver (1978) |
| s even, any n | Chen (2015) |
| k=2, any s | Daneshpajouh-Meunier-Mizrahi |
| n=sk, n=sk+1 | trivial / Meunier (2011) |
| s=3, k=3, all n | Chen-Parker-Zerbib (2026, partly by SAT) |
| s=3, k>=4, n >= k^3+3k^2 | Chen-Parker-Zerbib (2026) |
| s>=4 real, n >= max{ks, (s/2^q)(s(k-1)+1)} with q = floor(log2(s/2)) | Jonsson (2012, unrefereed), Cor. 1.6 |

CPZ restate Jonsson as "s>=4, n >= 2s(k-1)+2". That is NOT literally the threshold in Jonsson's Cor. 1.6. For s=5 the manuscript's threshold is n >= 12.5k-10, while CPZ write 10k-8. This is a minor paraphrase discrepancy and should be noted if anything depends on it.

## WHAT REMAINS OPEN (exact)

(A) s = 3, k >= 4, 3k+2 <= n <= k^3+3k^2-1. Jonsson reports that Meunier checked (n,k) = (14,4) by computer, so for k=4 the open range is n = 15..111. For k=5 it is n = 17..199, and for k=6 it is n = 20..323. This is the main open family. CPZ: "except for k=2, Meunier's conjecture for s=3 remained wide open."

(B) Odd s >= 5, k >= 3, sk+2 <= n below Jonsson's threshold. Only some of these n are actually open. This is my own derivation, not stated in any paper. Jonsson's main Theorem 1.3 holds for every integer t with 2 <= t <= s/2 and d = floor(tn/s) >= tk. It says chi(SG^s_{n,k}) >= (n/d) chi(SG^t_{d,k}). If the t-stable case is known at d (t even by Chen/Schrijver, t=3 by CPZ, ...), then this gives the conjecture whenever (tn mod s)(k-1) < d. With every known case plugged in, the residual open n are sparse. Computed in /tmp/open.py:
  - s=5: k=3 {17,22}; k=4 {22,24,27,32}; k=5 {27,29,32,37,42}; k=6 {32,34,37,39,42,47,52}
  - s=7: k=3 {23,30}; k=4 {30,37,38,41,44,45,48,52,55,59,66}; ...
  - s=9: k=3 {29,38}; k=4 {38,47,49,56}; ...
  - s=11: k=3 {35,46}; k=4 {46,54,57,60,68,71}; ...
  - n = sk+2 stays open for every odd s >= 5 and k >= 3, because the condition becomes 2t(k-1) < tk, which is false. So infinitely many (s,k) remain open.
  This analysis assumes Jonsson's unrefereed Theorem 1.3 is correct. Without it, everything with odd s >= 5, k >= 3, n >= sk+2 is open.
Also, the published SIAM/JCTA version of Meunier may contain more small computer checks: Jonsson cites "(r,s)=(2,3), n <= 2k+5, and (n,k)=(14,4)". I could NOT access the published version (the cermics.enpc.fr PDF timed out), and arXiv v1 lists only hypergraph (r=s) computations.

## BEST KNOWN BOUNDS/PARTIAL RESULTS
The upper bound n - s(k-1) always holds, via c(A) = min(min A, n-sk+s). For s=3 and mid-range n, there seems to be no nontrivial published general lower bound beyond the cases above. Jonsson's Thm 1.3 with t=... does not apply to s=3, since it needs t <= s/2 < 2. The CPZ method needs a Hilton-Milner bound for 3-stable sets plus Lemma 4.1 (which uses Theorem 4.2, a neighbourhood-complex embedding). Its threshold n >= k^3+3k^2 comes from a crude HM estimate. CPZ list the exact 3-stable Hilton-Milner number as open, and improving it would shrink range (A).

## QUERIES RUN (2026-11-27)
- WebFetch arxiv.org/abs/2607.12912 and /html; pdftotext of the PDF
- WebSearch: "s-stable Kneser graph chromatic number Meunier conjecture arXiv 2025 2026"
- WebSearch: Peng-An Chen "multichromatic number of s-stable Kneser graphs" Jonsson s >= 4 n large
- WebSearch: "stable Kneser" "Meunier" conjecture odd s 3-stable chromatic number open
- WebSearch: "stable Kneser" chromatic number "odd s" OR "s = 5" OR "3-stable" 2026
- WebSearch: Meunier conjecture stable Kneser graph AI solved OR AlphaEvolve OR GPT-5 OR Gemini
- WebSearch: mathoverflow s-stable Kneser graph chromatic number
- arXiv API: all:"stable Kneser", sorted by date (all 25 most recent results reviewed)
- arXiv API: abstracts for 2512.09674, 2606.24863, 2605.12909, 1711.06621, 2003.08255, 2509.22026, 0912.4748
- Semantic Scholar API: citations of arXiv:2607.12912 (empty); search hit HTTP 429 (rate-limited)
- OpenAlex: works citing Chen 2015 (W2160346379), 17 results reviewed
- curl aimpl.org/albertson/8/ (problem 8.1 text and status note)
- Wayback availability API plus download of Jonsson's manuscript
- curl cermics.enpc.fr Meunier PDF (TIMED OUT, not accessed)

## SOURCES CHECKED
- arXiv:2607.12912 (CPZ, Jul 2026): newest result on this problem. Settles s=3 for k=3 and for large n. States the open cases and gives the history.
- aimpl.org/albertson/8 (Problem 8.1, Shira Zerbib): status note mentions only Lovasz, Schrijver, Jonsson and Chen. Stale: no mention of k=2 or CPZ. No remarks.
- Jonsson manuscript (Wayback, 2025-04-01 snapshot): Thm 1.3 and Cor 1.6 as above. Says "s=3 remains nearly completely open".
- arXiv:1710.09434 (Frick): Remark 3.7 confirms Jonsson (s>=4, n large) and Chen (even s). Frick's own results are for hypergraphs.
- arXiv:1711.06621 (P.-A. Chen 2017): settles the ALMOST s-stable (path) version for r=2 and all s. That graph contains the s-stable one, so this does not imply the conjecture. Says s=3 is completely open.
- arXiv:2003.08255 (DMM): k=2 case.
- arXiv:2509.22026 (Daneshpajouh 2025): hypergraphs only (r=4; s=5,6). Nothing for graphs.
- arXiv:2610.17884 (Arana-Haxell-Kaiser-Stehlik, Oct 2026): G-stable Kneser graphs and k-tightness. Mentions s-stable graphs only as an example. No progress on Meunier.
- arXiv:2606.24863 (Structural reductions, v3 Aug 2026): proves Meunier's formula only for hypergraphs with uniformity q >= gamma*n and s <= cq. Says nothing about graphs (q=2).
- arXiv:2605.12909, 2512.09674, 2401.15198 and others: not relevant to the chromatic number.
- math.washington.edu event 2026-09-23 (Zerbib talk): repeats the CPZ results. No new claim.
- AI claims: none found for this problem. CPZ is conventional work (its SAT use is ordinary computation).
- Meunier's published version (cermics PDF): NOT ACCESSIBLE (timeout).
- Google Scholar: not queried directly (no access). Forward citations were done via OpenAlex instead.

## NOTES
- The scout's description is accurate. CPZ's threshold of k^3+3k^2 makes the s=3 window explicit and finite for each k. The smallest open instances are s=3, k=4, n=15,16,... (chi should be n-9, so n=15 needs a proof of non-5-colourability) and s=5, k=3, n=17 (chi should be 7, i.e. non-6-colourability).
- These small instances look very SAT-friendly. CPZ already did s=3, k=3, n <= 14 with CaDiCaL. Settling s=3, k=4 for n = 15..~30 by SAT is plausible. The whole range up to 111 (chi near 100 colours) is probably not, unless the HM threshold is improved by hand.
- The sparse odd s>=5 residual set (B) relies on Jonsson's unrefereed manuscript and on my own derivation. Both should be double-checked before being claimed.
