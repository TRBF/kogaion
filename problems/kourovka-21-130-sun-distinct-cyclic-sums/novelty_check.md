# Novelty re-check (Sec. 6.2 mode): Kourovka 21.130 / Sun Conj. 3.3(i), 2026-11-27

Conjecture: G is a finite abelian group of odd order and A ⊆ G with |A| = n > 2. Then A has a cyclic ordering whose n adjacent sums (wrap-around included) are pairwise distinct.

## Verdicts
| # | Claim | Verdict |
|---|---|---|
| R1 | n ≤ 7 in every odd-order abelian G (n = 6, 7 via halving-closed relation-pattern enumeration) | **NEW** for n = 6, 7. n = 3, 4, 5 are KNOWN (Shimizu repo, Oct 2026). |
| R2 | n ≤ 12 in every elementary abelian Z_p^k, p odd (Combinatorial Nullstellensatz certificates) | **NEW** (as a result). The method is standard (Alon CN; the Hicks–Ollis–Schmitt style computer-coefficient approach used for distinct *partial* sums). It is still UNVERIFIED per lemmas.md L9. |
| R3 | Every AP {x+kd : 0≤k<L}, 3 ≤ L ≤ ord(d), in every odd-order abelian G | **NEW, but mostly elementary.** See the notes on which sub-ranges are trivial or already known. |

## Detail
**R1.**
- The Shimizu repo (github.com/yygotm/sun-adjacent-sums-deletion; only commits d4a3c76 and 1ded02e, 2026-10-11/12, tag v1.0; no other branches) states in proofs/small-sets-and-coset-complements.md §1 a Theorem covering exactly: sizes 3, 4, 5; G; G∖{a}; complements of cosets; unions of exactly 3, 4 or 5 cosets of one subgroup; deletions of 2, 3 or 4 elements; and the large-G dense case via Müyesser–Pokrovskiy Thm 6.9.
- I read the whole repo and grepped every doc. There is **no n = 6 or 7, no AP family, and no Nullstellensatz.**
- Computation up to |G| ≤ 35 (Shimizu) and |G| < 30 (Ji, reported in Sun 1811.10503v6 §4 and in Sun's 2020 CNT talk 6) covers finitely many groups only. Neither gives a uniform statement for all G.
- Sun 1309.1679 v1–v9 and 1811.10503 v1–v6 contain no small-n theorem for 3.3(i). The 3.3(i) remark only gives the torsion-free case.
- No other paper or repo found has a small-n uniform result.

**R2.**
- I found no polynomial-method treatment of the *cyclic adjacent-sum* problem anywhere.
- Existing CN work is on neighbouring problems:
  - Snevily for Z_p: Alon 2000; DKSS 2001; Arsovski 2011.
  - Distinct partial sums: Hicks–Ollis–Schmitt arXiv:1809.02684; Costa–Della Fiore–Ollis–Rovner-Frydman arXiv:2203.16658; Kravitz arXiv:2407.01835; Costa et al. arXiv:2603.20961. I grepped each of these full texts: none treats cyclic adjacent sums or Sun's conjecture.
  - An ELTE 2026 MSc thesis on CN applications has nothing on this.
- Known corollaries do not reach R2. Rectification combined with Sun's torsion-free remark gives Z_p only for p > 4^{n−1}, so it says nothing for Z_p^k with k ≥ 2 or for small p.
- Caveat: the technique is routine (HOS-style), so the novelty is in the result and the certificates, not the method.

**R3.**
- Reduction: the problem reduces to {0,…,L−1} ⊂ Z_m with m = ord(d) odd.
- Ranges that are trivial or already known:
  - **Odd L:** the natural order works. The sums 1, 3, …, 2L−3 plus the even wrap L−1 are distinct mod odd m by a parity argument. This is a one-line observation in the spirit of Sun's own remark after Conj. 3.10.
  - **L ≤ (m+1)/2:** trivial, since the integer sums never wrap.
  - **L = m:** BGHJ 1991 (harmonious groups).
  - **L = m−1:** BGHJ #-harmonious; Javaheri–de Wolf.
  - **L = m−2, m−3, m−4:** Shimizu deletion theorems, applied inside the cyclic subgroup ⟨d⟩ after translation.
  - **L ≥ m−√m, m large:** Müyesser–Pokrovskiy Thm 6.9.
- **Genuinely new content:** even L with (m+1)/2 < L ≤ m−5, for m below the M–P threshold or L < m−√m. The single recursive family C_L, valid simultaneously for all odd m ≥ L, is not found anywhere.
- Harmonious literature checked, none with sub-AP or fixed-size subset results:
  - BGHJ;
  - Ollis DS10 v3 (2025), §3.2;
  - Javaheri–de Wolf arXiv:2408.16207. Their "harmonious subset" means the sum multiset equals A itself, which is a different and stronger notion. Their only general-subset statement is a conjecture: G∖B is harmonious for |G| ≥ f(|B|).
  - Javaheri arXiv:2511.13430, 2511.19285, 2512.08830.
- The graph-labelling notions are not equivalent: felicitous and harmonious labelling of C_n use labels from Z_q with q = |E|, and "harmonious order" asks for the minimal modulus for *some* labelling.

## QUERIES RUN (all 2026-11-27)
WebSearch:
1. "Kourovka" 21.130 Sun adjacent sums
2. distinct adjacent sums cyclic arrangement subset abelian group odd order Combinatorial Nullstellensatz
3. harmonious ordering subset arithmetic progression adjacent sums distinct cyclic group
4. "adjacent sums" "pairwise distinct" subset "odd order" abelian group arithmetic progression 2025 OR 2026
5. rainbow Hamilton cycle sum coloring Cayley sum graph subset abelian group odd order Sun conjecture
6. mathoverflow Sun conjecture numbering a_1+a_2, …, a_n+a_1 pairwise distinct abelian group odd order
7. Ollis "Sequenceable groups and related topics" harmonious subsets "harmonious" sequence subset of group
8. "harmonious order" of graphs cycle injection Z_m distinct edge sums
9. circular permutation 0,1,...,n-1 adjacent sums distinct modulo m odd arrangement
10. Combinatorial Nullstellensatz cyclic ordering "distinct" sums consecutive elements Z_p polynomial method Hamiltonian cycle rainbow small n coefficients computed
11. "adjacent sums" OR "consecutive sums" circular arrangement subset "Z_p" polynomial method distinct Snevily cyclic variant
12. Sun conjecture 3.3 circular permutation distinct adjacent sums odd order group proof 2026 arXiv
13. zenodo OR github "distinct adjacent sums" odd order abelian group subset small cases Lean
14. felicitous labeling cycle edge sums mod q distinct vertex labels …
15. "Sun" "adjacent sums" conjecture "Z/pZ" OR "cyclic group of prime order" partial result small subsets polynomial method 2025
16. site:mathoverflow.net arrange subset abelian group cycle so that sums of adjacent elements are distinct
17. site:math.stackexchange.com arrange numbers in a circle adjacent sums distinct modulo odd n subset
18. Müyesser Pokrovskiy random Hall-Paige rainbow Hamilton cycle subset sum coloring sparse sets "any subset" odd order abelian

arXiv listing search (all fields):
- "adjacent sums abelian", "distinct adjacent sums", "harmonious subset", "circular permutation distinct sums" (only hit: 1309.1679), "cyclic ordering distinct sums". I resolved all 36 hit titles via the export API and none is relevant.

OEIS:
- "adjacent sums" "pairwise distinct" Sun: no hits.
- "adjacent sums" circular permutation distinct modulo: no hits.

Semantic Scholar forward citations:
- arXiv:1309.1679: 11 citers, none relevant.
- arXiv:2408.16207: Javaheri ×2, read.
- arXiv:2204.09666 (Müyesser–Pokrovskiy): 31 citers. Relevant ones downloaded and grepped: 2511.13430, 2511.19285, 2512.08830, 2509.05280, 2610.21600, 2610.34424, 2611.18059, 2609.19114, 2412.13945. None mentions Sun 3.3(i), adjacent sums of subsets, or APs. (Also already cleared in lit_check: 2610.40712.)
- arXiv:1811.10503: HTTP 429, not retrieved.

GitHub:
- cloned yygotm/sun-adjacent-sums-deletion (full), aliromman/math, A-rlong/hou-sun-conjecture-proof;
- listed yygotm's repos (no follow-up Sun repo) and aliromman PRs (only #18 on 3.3(ii)).

## SOURCES CHECKED
- arXiv:1309.1679 v1–v9 PDFs: Conj. 3.3 plus Remark 3.3 only (Snevily/Arsovski, torsion-free case). No partial results on small n or APs.
- arXiv:1811.10503 v1–v6: only v6 mentions 3.3(i), giving Ji's check for |G| < 30. Conj. 4.10 is the 3-term analogue.
- Sun's slides:
  - Graz 2016: states a *variant* hypothesis, "2∤n or n∤|G|", for an arbitrary finite abelian G, with no partial results.
  - NJU CNT-talk6 (2020): Ji's check. Its remark "open even for Z/pZ" refers to the 3-term conjecture.
  - CNT-talk5: nothing.
- Kourovka arXiv:1401.0300: latest is v50 (2 Nov 2026). 21.130 is unmarked.
- Shimizu repo: n = 3, 4, 5; deletions k ≤ 4; cosets; unions of 3–5 cosets; M–P dense case; computation |G| ≤ 35. No 6, 7, AP or CN. Its README says "We do not claim that the results are new".
- aliromman/math SunCircularDifferences: disproof of 3.3(ii) only.
- A-rlong/hou-sun-conjecture-proof: Hou–Sun primitive-sum conjecture (A = F_q), not 3.3(i).
- Ollis DS10 v3 (2025): harmonious groups and #-harmonious, plus Javaheri–de Wolf. No subset-size or AP results.
- Javaheri–de Wolf arXiv:2408.16207: harmonious subsets in the strong sense (sum set = A). G∖{involution} only, plus a conjecture.
- Javaheri 2511.13430 / 2511.19285 / 2512.08830: whole-group and #-harmonious variants, partial-sequencing extensions (M–P based). Not relevant.
- HOS 1809.02684, CDOR 2203.16658, Kravitz 2407.01835, Costa et al. 2603.20961: partial sums only.
- ELTE 2026 thesis "Applications of the Combinatorial Nullstellensatz": irrelevant.
- Not accessed: Google Scholar, zbMATH (no direct access). MathOverflow and MSE were reached only through web search, with no thread found.

## NOTES
- R3's "new" range is narrower than the headline suggests. Odd L and L ≤ (m+1)/2 are near-trivial, and L ≥ m−4 is known. A writeup should say this explicitly and credit BGHJ, Shimizu and M–P for the near-full range.
- The 2016 Graz statement differs from 1309.1679 and Kourovka: there the hypothesis is "2∤n or n∤|G|" with G arbitrary. The R1–R3 results address the odd-|G| version.
- AI activity: there is active AI-assisted work on Sun's Section 3 conjectures (Shimizu Oct 2026; aliromman Nov 2026). Re-check GitHub and Zenodo right before any release.
