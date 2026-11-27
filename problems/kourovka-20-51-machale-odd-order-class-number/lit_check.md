# Lit check: Kourovka 20.51 (D. MacHale): odd t as the class number of an odd-order group

VERDICT: OPEN (confidence med). It is computationally verified far out, and a full proof seems to need number-theoretic input. It is not solved in print and does not follow trivially from a known construction.

## Exact statement (checked in arXiv:1401.0300v50, 2 Nov 2026, and the Kourovka site's Nov 2026 file 21tkt.pdf plus 21upd.pdf)
"20.51. Is it true that for every odd integer t > 3 there exists a finite non-abelian group G of odd order with exactly t conjugacy classes?" D. MacHale, 20th Issue (2022).
It has no `*` (solved) mark and no `♯` (unverified AI solution) mark, and it has no comment. It is not among the problems updated in the Nov 2026 update list.
It matches the scout's statement.

## CITATION(S)
- S. M. Buckley, D. MacHale, "Conjugate deficiency in finite groups", Irish Math. Soc. Bull. 71 (2013) 13–19, doi:10.33232/bims.0071.13.19. This is THE key prior source.
  - Problem 7 there asks whether every odd n > 3 can be written as n = p + (q−1)/p with primes 2 < p < q and p | q−1. That group is the nonabelian group of order pq, which has exactly that many classes.
  - Ch. van den Bosch (personal communication) verified Problem 7 for 3 < n < 10,000,001.
  - The paper says that this "provides an answer to the following question posed by the second author in [Kourovka, 17th ed., 2010]: For each odd k > 3, does there exist an odd order non-abelian group with exactly k conjugacy classes?" That is the same question as 20.51. I could not find it as a numbered problem in the current Notebook under number 17.x. The Kourovka entry 20.51 dates from 2022.
- I found no paper, preprint, or MO thread that answers 20.51 in full.

## WHAT REMAINS OPEN
The full statement is open. Since k(G × C_c) = c·k(G), the set S of achievable t is closed under multiplication by odd c. So 20.51 is equivalent to two conditions:
- t = 9 is achievable. C_19 ⋊ C_3 has k = 3 + 18/3 = 9.
- every prime t ≥ 5 is achievable.

3 is never achievable, so for t = 3^a with a ≥ 2 use 9 × C_{3^{a−2}}. The hard core is therefore prime t.

## BEST KNOWN BOUNDS/PARTIAL RESULTS
- Frobenius groups F_q ⋊ C_m give k = m + (q−1)/m. More generally, A ⋊ C_m with A a fixed-point-free C_m-module of order N gives k = m + (N−1)/m. N can be any odd number whose prime-power parts p^a all satisfy m | p^a − 1.
- Our own check (compute/frobenius_prime_t_check.py, 2026-11-27): every prime t in [5, 5·10^6] is m + (N−1)/m with N admissible. The largest m needed is 185, and m = 3 suffices for about 45% of cases. Hence every odd t in (3, 5·10^6] is realized.
- The van den Bosch result (n < 10^7, primes p and q only) is stronger in range but uses only the narrow family.
- Why a uniform proof is hard: within each cyclic-complement family, realizability of t is a condition of the form "m(t−m)+1 is an m-norm". This is a Goldbach/Schinzel-type additive-prime condition with no known unconditional proof. Every family I tried, including the 3-group-kernel family (P × B) ⋊ C_3 with k = 3^{n−1}·b + 8 and the multi-module formula of Ferudun's Thm 1.4 (see the 20.52 lit check), gives a value set of density zero or a norm-form condition.
- A resolution needs either a cleverer family with a genuinely free linear parameter or a sieve argument over infinitely many families. Neither is in the literature.

## QUERIES RUN (2026-11-27)
WebSearch was unavailable: the session quota of 200 was exhausted by other agents. All searches below used direct APIs and WebFetch.
- Kourovka PDF arXiv:1401.0300 (v50), grep "20.51", "MacHale", "odd order ... conjugacy classes", the archive, and the index.
- Kourovka site kourovkanotebookorg.wordpress.com: Nov 2026 21tkt.pdf and 21upd.pdf, grep 20.51/20.52.
- arXiv search (WebFetch): "MacHale"; "\"odd order\" \"conjugacy classes\" Kourovka"; abstract search "\"odd order\" \"number of conjugacy classes\"" (sorted newest); "Kourovka MacHale"; "Burnside congruence 16 odd order conjugacy classes"; "Kourovka" (all results, newest first, about 60 items 2024–2026); "\"conjugate deficiency\""; "\"number of conjugacy classes\" \"odd order\" Frobenius".
- The arXiv export API was rate-limited (HTTP 429), so I could not use it.
- MathOverflow (StackExchange API): "odd order conjugacy classes", "number of conjugacy classes odd order group", "Burnside 16 odd order", "class number odd order group". Nothing relevant came up. The closest was MO 77517, "number of conjugacy classes and the order of the group", which is generic.
- Crossref: "MacHale conjugacy classes odd order"; "groups of odd order number of conjugacy classes"; "Burnside congruence conjugacy classes odd order 16"; "class number of groups of odd order"; "MacHale Kourovka".
- OpenAlex: forward citations of Buckley–MacHale 2013 (3 citing works); searches "conjugate deficiency", "conjugacy deficiency", "class number odd order group".
- Semantic Scholar API was rate-limited (429), so I could not use it.
- Zenodo API: "Kourovka 20.51", "Kourovka 20.52", "\"Problem 20.51\"", "\"odd order\" \"conjugacy classes\"", "\"conjugate deficiency\"", "MacHale odd", "Ferudun Kourovka".
- HF dataset ulamai/UnsolvedMath (search "MacHale").
- OEIS search "MacHale". The other OEIS queries returned null.

## SOURCES CHECKED
- arXiv:1401.0300v50 (2 Nov 2026): 20.51 is unmarked and has no comment.
- Kourovka site Nov 2026 21tkt.pdf and 21upd.pdf: 20.51 is unchanged and not in the update list.
- Buckley–MacHale, IMS Bull. 71 (2013): Problem 7, verified to 10^7, and the link to this question (details above).
- Heffernan–MacHale, IMS Bull. 85 (2020), "Values of f(G) for groups of odd order with Pr(G) ≥ 11/75": tables of odd-order groups with large commuting probability. It is not about 20.51.
- Heffernan–MacHale 2024, PRIA, "groups with at most nine non-central classes": not relevant.
- Hegarty–MacHale 2009 (arXiv:0905.0993), minimal odd-order automorphism groups: not relevant.
- Buckley–MacHale–Ní Shé 2015, "Degree sum deficiency" (PRIA): about |G| − T(G), not k(G).
- Dolan–MacHale–MacHale 2016, IMS Bull.: not relevant.
- arXiv:2608.03003 (Beyer de Ryke, Kourovka 21.88, cp(G) ≠ 1/17 for odd order): uses Burnside's congruence and the Frobenius count 1 + (w−1)/p. It does not mention 20.51 or 20.52.
- arXiv:2607.17477, 2608.29219, 2611.18465 (multi-problem Kourovka solution papers, AI-assisted): grep finds no 20.51 or 20.52.
- Zenodo 10.5281/zenodo.23685551 (A. Ferudun, Oct 2026): about 20.52 only, with nothing on 20.51.
- HF ulamai/UnsolvedMath record 701709: status "open".
- MO: nothing relevant.

## NOTES
- The question is "elementary" and heavily verified numerically (Buckley–MacHale/van den Bosch to 10^7 with the pq family; our check to 5·10^6 with general cyclic-complement Frobenius groups). The answer is almost certainly YES.
- The risk is in the proof, not in counterexamples. Every natural family reduces to additive prime / norm-form problems, for example: is there an odd m with m(t−m)+1 prime? Expect any "proof" to need a genuinely new family. A heuristic or computational covering alone would not be accepted.
- A possible angle: find a family with k(G) = a·n + b for ALL n, which would require an unconstrained parameter. Direct products only multiply, so a different mechanism would be needed.
- AI-assisted Zenodo preprints targeting Kourovka problems, such as Ferudun's, are appearing at a high rate. Re-check Zenodo and arXiv before claiming anything.
