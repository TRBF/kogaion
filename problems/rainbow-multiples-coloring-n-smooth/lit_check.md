# Literature check: rainbow-multiples-coloring-n-smooth (MO 26358 / Caicedo–Chartier–Pach)

Date of check: 2026-11-27

```
VERDICT: PARTIALLY SOLVED. The general question ("for every n?") was answered NEGATIVELY in Sept 2026
(arXiv:2609.15081, Wang–Wang: n=205 and n=211 have no n-satisfactory coloring). The question "for WHICH n"
stays open. The smallest open n is 195 (it is known that n0 := min{n : no coloring} is 195 or 205).
```

## Exact statement (Caicedo–Chartier–Pach, EJC 28(1) (2021) P1.34, arXiv:1902.00446v2, Question 1.2)
> Question 1.2. Given any positive integer n, is there a coloring of the positive integers using n colors such that
> for any positive integer a, the numbers a, 2a, ..., na all have different colors?

Such a coloring is called **n-satisfactory**. Equivalent forms: (i) chi(B_n) = n, where B_n is the graph on N with
a~b iff max(a,b)/gcd(a,b) <= n (Bosek–Dębski–Grytczuk et al., Discrete Math 2018). (ii) Grytczuk's "Rainbow Cascades
Conjecture" (Eur. J. Combin. 2021). (iii) T_n = {exponent vectors of 1..n} tiles Z^{pi(n)} by translations (CCP §2.3).
(iv) Equivalent for each fixed n to the cascade-list-coloring and ironic-decoration conjectures (Grytczuk Conj. 6–9),
per Wang–Wang Prop. 6.1. The MO wording matches the paper's; the statement.md is accurate.

## CITATION(S)
- A. E. Caicedo, T. A. C. Chartier, P. P. Pach, *Coloring the n-smooth numbers with n colors*, EJC 28(1) (2021) P1.34, doi:10.37236/8492, arXiv:1902.00446. States the question is open.
- R. W. Forcade, A. D. Pollington, *What is special about 195? Groups, nth power maps and a problem of Graham*, Number Theory (Banff 1988), de Gruyter 1990, 147–155. 195 = least n with no "G-satisfactory group" (so no multiplicative coloring).
- S. R. Blackburn, J. F. McKee, *Constructing k-radius sequences*, Math. Comp. 81 (2012) 2439–2459, arXiv:1006.5812. Lists the n <= 300 with no cyclic logarithm (195, 205, 208, 211, ...).
- **L. Wang, R. Wang, *Obstructions to coloring arithmetic graphs*, arXiv:2609.15081 (v1, 14 Sep 2026; not yet refereed; AI-assisted, GPT-6 Astra disclosed).** Theorem 1.1: chi(B_205)=206, chi(B_208)=208, 212 <= chi(B_211) <= 213, and n0 in {195, 205}, 195 <= chi(B_195) <= 196.

## Known results by n (as of 2026-11-27)
| n | status | source |
|---|---|---|
| 1 <= n <= 194 | YES (multiplicative/cyclic-logarithm coloring) | CCP Thm 1.6(5), FP90, BM12; **re-verified here by exhaustive search: a cyclic logarithm exists for every n <= 204 except 195** |
| n+1 prime, 2n+1 prime, n = p^2 - p, n with a strong representative, n with any abelian partial G-isomorphism | YES | CCP Thm 1.6 |
| **195** | **OPEN** (smallest open). No group logarithm (195 = 3·5·13 squarefree, so only the cyclic group, and none exists; re-verified here). chi(B_195) in {195,196} because 197 is prime. A nonmultiplicative coloring is not ruled out; the 205 method (two-prime polygon decomposition) does not apply to 3 prime factors | FP90; WW26 §7 |
| 196–204 | YES (cyclic logarithms) | BM12; WW26; re-verified here |
| **205** | **NO**: chi(B_205)=206 (computer-assisted: periodic-reduction + two finite quotient families excluded) | WW26 Thm 4.1 |
| 206, 207, 209, 210 | YES (not groupless; 206 weights given explicitly in WW26 App. A, verified here) | CCP Table 5.1, WW26 |
| **208** | **YES**: noncyclic coloring via Z_104 x Z_2 (corrects CCP Table 5.1, which listed 208 as groupless). Weights verified here: they give 208 distinct values on 1..208 | WW26 Prop 5.1 |
| **211** | **NO**: 212 <= chi <= 213 | WW26 Cor 3.3 |
| any prime q | coloring exists **iff** a cyclic logarithm of length q exists (WW26 Thm 3.1; elementary: Frobenius congruence S^q ≡ Σ D_{m^q} mod q + cyclotomic argument; I checked the proof, it is correct and short) | WW26 Thm 3.1 |
| groupless primes 227, 229, 257, 263, 269, 271 (and every other prime in CCP Table 5.1: 283, 307, 313, 317, 331, 337, 347, 349, 353, 373, ...) | NO, by WW26 Thm 3.1 + nonexistence of cyclic logarithm. (Not stated in WW26; it follows immediately. I re-ran the exhaustive search for 211, 227, 229, 257, 263, 269, 271: no logarithm, each in < 20 s; for 223, 233, 239, 241, 251 a logarithm exists) | derived here |
| other composite groupless n (212, 214, 217, 218, 220, 235, 242, ...) | OPEN (some may have noncyclic group colorings, as 208 does, since CCP Table 5.1 is now known to contain at least one error) | — |
| n=6, 8 | nonmultiplicative colorings exist (continuum many of K_n) | CCP §5.2–5.3 |
| n <= 5 | all colorings classified; all multiplicative ones for n <= 8 | CCP |

## WHAT REMAINS OPEN
1. **n = 195** (the smallest open case; equivalently, is n0 = 195 or 205?). Explicitly posed in WW26 §7.
2. Whether chi(B_211) is 212 or 213; Question 1.3 of CCP (bound on the number of colors needed).
3. Composite groupless n other than 205 and 208: does T_n tile Z^{pi(n)} at all? For n = pq the WW26 method might extend; for n with 3 or more prime factors (like 195) no reduction to a finite search is known.
4. Is the set of n with no coloring infinite? (By Thm 3.1 this follows if infinitely many primes have no cyclic logarithm. That is plausible from the BM12 numerics but not proved. CCP Q5.3 asks the same for groupless n.)
5. CCP's other questions (2.2, 2.8, 2.10, 2.13, 2.16, 2.17, 3.11, 6.1) are untouched as far as I found.

## BEST KNOWN BOUNDS / PARTIAL RESULTS
See the table. n0 in {195, 205}; 195 <= chi(B_195) <= 196; chi(B_205) = 206; 212 <= chi(B_211) <= 213.

## Independent verification done here (2026-11-27)
- C backtracking over weights h(p) in Z_n (h(1)=0, h(2) normalized to a divisor of n via unit scaling; primes > n/2 are free singletons): a cyclic logarithm exists for every 3 <= n <= 204 except 195; none exists for 195, 205, 208, 211, 227, 229, 257, 263, 269, 271. All runs finished (none timed out). This matches BM12/FP90.
- Checked the explicit weight tables in WW26: the 208 coloring (Z_104 x Z_2), and the length-206 and length-213 logarithms all give bijections on [n].
- Read the WW26 Theorem 3.1 proof line by line. It is correct. Hence n = 211 is a counterexample using only elementary arguments plus a 3-second exhaustive search, independent of the long computer-assisted 205 argument.
- The 205 proof (WW26 §4: ergodic/spectral periodic reduction, Lemma 4.5 two-prime quotient, computer checks in Lemma 4.2) was **not** independently verified. It is new (Sept 2026), unrefereed, and AI-assisted. Because 211 is a clean counterexample, the overall NEGATIVE answer does not depend on it. It matters only for whether n0 = 205 or n0 = 211 if 195 turns out colorable. (If the 205 proof failed: n0 in {195, 205, 211}.)

## QUERIES RUN (2026-11-27)
- StackExchange API: question 26358 body, all 7 answers, all comments on the question and on every answer; `/questions/26358/linked`; MO search "rainbow cascades", "satisfactory coloring", "a, 2a, ..., na".
- arXiv abs + PDF: 1902.00446 (full text read: intro, Thm 1.6, §5.1, §6 open questions); 2609.15081 (full text read); abs pages 2610.12087, 2607.00934.
- arXiv listing search (sorted newest): "rainbow cascades", "arithmetic graph chromatic", "satisfactory coloring", "n-smooth numbers colors", "Graham gcd coloring", "cyclic logarithm". Later queries ("groupless", "Forcade", "Caicedo Chartier Pach", "Pilz conjecture") returned empty pages, probably rate-limiting, so they are **not** effective searches.
- Semantic Scholar API: citations of arXiv:1902.00446 / DOI 10.37236/8492 (12 citing works); citations of Mitchell 2023 (exco.2023.100099); citations of arXiv:2609.15081 (none).
- OpenAlex: works citing 10.37236/8492; works citing Bosek et al. 2018 (10.1016/j.disc.2017.11.006); works citing arXiv:2609.15081 (none); search "groupless Forcade Pollington".
- WebSearch: unavailable (session web-search budget exhausted). **Google Scholar, zbMATH, OEIS A204811 page, and blogs were not checked directly in this pass.**

## SOURCES CHECKED
- https://mathoverflow.net/q/26358 : open. Key answer 85536 (Caicedo, 2012): "the first open instance ... is n = 195". Protsak's Chebotarev answer (26415) is flawed: Kuperberg/Petrov comments, and FP90's 195 refutes it. Last activity 2012/2016. No recent answer reports a resolution.
- arXiv:1902.00446 / EJC P1.34 (2021): "The question remains open". Thm 1.6 gives YES for n < 195, n+1 or 2n+1 prime, n = p^2 - p, strong representatives, abelian partial isomorphisms. Table 5.1 lists groupless n <= 500.
- arXiv:2609.15081 (Wang–Wang, Sep 2026): **negative answer**. chi(B_205)=206, 211 fails, 208 succeeds, n0 in {195,205}. Proves the Rainbow Cascades conjecture and Grytczuk's Conj. 6–9 false.
- arXiv:2610.12087 (Campbell, Oct 2026): claims a proof of the Forcade–Pollington conjecture that any group extending multiplication on [k] is abelian. Related, but it does not settle any coloring case (it means "groupless" is the same as "no abelian group").
- arXiv:2607.00934 (Holdridge–Pach 2026), SIAM J. DM 2026 "A sumset version of a conjecture of Pilz" (arXiv:2409.15075), Bull. Aust. Math. Soc. 2024 "On a conjecture regarding the symmetric difference...": these concern Pilz's conjecture (CCP §1.4), not the coloring question.
- Mitchell, "Rainbow Cascades and permutation-labeled hypercube tilings", Examples & Counterexamples 2023; Mitchell, Discrete Math 342 (2019) 111602: constructions and reformulations, no resolution.
- Grytczuk, Eur. J. Combin. 91 (2021) 103213: states the Rainbow Cascades Conjecture as open.
- Bosek–Grytczuk arXiv:2005.14283; "Latin squares from multiplication tables" JCD 2021; arXiv:2307.07733: tangential, no resolution.

## NOTES
- **The scout's "open per EJC 2021; no later resolution" is stale.** As of Sept 2026 the universal question has a negative answer (n = 211, essentially rigorous; n = 205, computer-assisted). The remaining tractable target is **n = 195**: decide whether T_195 (195 points in Z^44) tiles Z^44. Equivalently, decide whether a nonmultiplicative 195-coloring exists. No group coloring exists. WW26 says the missing step is reducing an arbitrary tiling by T_195 to a bounded finite search; their argument for 205 = 5·41 uses |T| = pq.
- Possible attack lines for 195: (a) find a periodic, nonmultiplicative tiling by SAT on a finite quotient group (positive answer); (b) extend the WW26 reduction to |T| = pqr (negative answer).
- The statement.md tractability note ("find the smallest n not covered by known criteria and settle it") points at n = 195, and settling it would now determine n0.
- The prime case is fully reduced to a finite search (WW26 Thm 3.1), so primes give no new research target.
- Caveat on CCP Table 5.1: 208 is listed as groupless but has a Z_104 x Z_2 coloring, so the table (Forcade's data) seems to record only the absence of cyclic logarithms for some n. Do not treat composite non-squarefree entries as "no multiplicative coloring" without checking.
