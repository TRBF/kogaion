# Lit check: Kourovka 20.52 (D. MacHale): |G| − k(G) = 16m for odd-order G

VERDICT: PARTIALLY SOLVED. The question is open in full and in the Notebook. It reduces to m = 2^j, and all j ≤ 120 are settled except j ∈ {14, 34, 64} (unrefereed, AI-assisted preprint). The first open case is m = 2^14 = 16384, i.e. r(G) = 2^18.

## Exact statement (checked in arXiv:1401.0300v50, 2 Nov 2026, and Kourovka site Nov 2026 21tkt.pdf)
"20.52. A famous result of Burnside states that if k(G) is the number of conjugacy classes of a finite group G of odd order, then |G| − k(G) is divisible by 16. Is it true that for every integer m > 0 there exists a finite non-abelian group G(m) of odd order such that |G(m)| − k(G(m)) = 16m?" D. MacHale, 20th Issue (2022).
It has no `*` mark, no `♯` mark, and no comment. It is not in the Nov 2026 update list. It matches the scout's statement.

## CITATION(S)
- S. M. Buckley, D. MacHale, "Conjugate deficiency in finite groups", Irish Math. Soc. Bull. 71 (2013) 13–19, doi:10.33232/bims.0071.13.19.
  - The paper defines r(G) = |G| − k(G) and notes r(A × G) = |A|·r(G).
  - Its Problem 5 asks: "For each k ≥ 4, is there an odd order group G with r(G) = 2^k?" The paper says that a positive answer gives all 16l. So 20.52 is equivalent to BM13 Problem 5.
  - The answer is yes for 4 ≤ k ≤ 12 (m = 2^j, j ≤ 8), via groups of orders 21, 39, 75, 147, 291, 579, 1161, 2307, 4221.
  - The paper also gives |G| ≤ 27·r(G)/16 for non-abelian odd G.
- A. Ferudun, "Groups of Odd Order with Conjugate Deficiency 16m (Kourovka Notebook Problem 20.52)", Zenodo, 27 Oct 2026, doi:10.5281/zenodo.23685551 (record 23685552, with GAP/Python certificates and a verification report). Unrefereed and declared AI-assisted.
  - Thm 1.2: explicit groups for all j ≤ 13. So every m with v_2(m) ≤ 13 works, in particular all m < 16384.
  - Thm 1.3 (computer-assisted, exact certificates): all 15 ≤ j ≤ 120 except j ∈ {34, 64}.
  - Thm 1.4: a class-number formula for (M_1 × … × M_t) ⋊ H, with H acting on M_i through cyclic H/K_i fixed-point-freely: k(G) = Σ_S Π_{i∈S}(|M_i| − 1)·k(K_S)/|H:K_S|.
  - Example: (C_13 × C_337) ⋊ 3^{1+4}_+ has r = 2^20.
  - Prop 1.6: for j = 14, no group exists in several large families. These include P × F with F a Frobenius group with abelian kernel and prime-order complement, A ⋊ H with |H| ≤ 375, and others.
  - The author states explicitly: "We do not decide Problem 1.1 … The question remains open, first for m = 2^14."

## WHAT REMAINS OPEN
- Reduction (trivial, in BM13): 20.52 holds iff for every j ≥ 0 there is an odd-order G with r(G) = 2^{j+4}.
- Open exponents: j = 14, 34, 64 (by Ferudun; unrefereed) and all j > 120. For j > 120 there is no general construction, only case-by-case certificates.
- A uniform family covering all j, or an obstruction for any single j, is unknown.
- The search window for j = 14 is |G| ≤ 27·2^14 = 442,368. Odd orders up to that bound are not all classified; Ferudun cites orders like 3^10·5.

## BEST KNOWN BOUNDS/PARTIAL RESULTS
- BM13: j ≤ 8.
- Ferudun 2026: j ≤ 13, and 15 ≤ j ≤ 120 except j ∈ {34, 64}. Consequently all m with v_2(m) ∈ [0,120] \ {14, 34, 64}.
- Our own independent observations (2026-11-27, compute/pow2_family_check.py):
  - (a) A ⋊ C_3 Frobenius gives r = 8(|A| − 1)/3, so we need |A| = 3·2^{j+1} + 1 to be a 3-norm. For j ODD, 3·2^{j+1} + 1 = 3x^2 + 1 with x = 2^{(j+1)/2}. Every prime divisor ℓ then has −3 as a square mod ℓ, so ℓ ≡ 1 (mod 3). Hence it is always a 3-norm. **So every odd j is solved by C_N ⋊ C_3, N = 3·2^{j+1} + 1.** This is a clean infinite family that Ferudun does not state in this form; I checked the abstract and intro.
  - (b) With a maximal-class 3-part, (Z_3[ω]/λ^n × B) ⋊ C_3 gives r = 2^{j+4} iff 3^{n−1}·b = 2^{j+1} + 1 with b a 3-norm.
  - Combining (a) and (b), the even j ≤ 63 that remain uncovered are: 10, 14, 16, 24, 32, 34, 46, 50, 52, 54, 58. Ferudun covers all of these except 14 and 34 with richer families.
  - So the open core is EVEN j, which is consistent with all three of Ferudun's open exponents (14, 34, 64) being even.
- Character-theoretic reformulation: r(G) = 2·Σ_{pairs {χ, χ̄}} (χ(1)^2 − 1). So we need Σ_pairs T_{(χ(1)−1)/2} = 2^j, where T is the triangular number. Since 3 | d^2 − 1 when 3 ∤ d, there must be a degree divisible by 3, so 3 | |G| (Hirsch). Mod 3, the number of irreducible characters of degree divisible by 3 is ≡ −2^j (mod 3).

## QUERIES RUN (2026-11-27)
These are the same as for 20.51, run jointly; see ../kourovka-20-51-machale-odd-order-class-number/lit_check.md. WebSearch was unavailable (quota exhausted); the arXiv export API and Semantic Scholar were rate-limited (429). In addition:
- OpenAlex search "conjugate deficiency". This found the Ferudun Zenodo preprint.
- OpenAlex cited-by for Buckley–MacHale 2013: 3 works. These are Buckley–MacHale–Ní Shé 2015, Dolan–MacHale–MacHale 2016, and arXiv:2608.03003. None solves the problem.
- Zenodo API: "\"conjugate deficiency\"" (only Ferudun), "Kourovka 20.52", "Ferudun Kourovka" (no follow-up 20.52 version found).
- HF ulamai/UnsolvedMath record 701710: status "open".

## SOURCES CHECKED
- arXiv:1401.0300v50 and the Kourovka Nov 2026 files: 20.52 is unmarked, with no comment.
- Buckley–MacHale 2013 (read in full): Problem 5 is equivalent to 20.52; j ≤ 8 is done; the full t(n) table is given for n ≤ 30.
- Ferudun 2026 Zenodo (read the abstract, intro, and references): this is the state of the art. I spot-checked the arithmetic of the j = 16 example: 1064583 − 16007 = 2^20. I did NOT re-run its certificates.
- arXiv:2608.03003 (Kourovka 21.88): related MacHale problem, solved. It uses Burnside's congruence and is not about 20.52.
- arXiv:2607.17477, 2608.29219, 2611.18465: no 20.52.
- MO: nothing relevant.

## NOTES
- The answer is almost certainly YES heuristically. Even j is the hard half (odd j is trivial by (a) above).
- A credible contribution would be any of the following:
  - (i) a group for j = 14 (r = 2^18, |G| ≤ 442,368). This is feasible by a targeted GAP search over orders 3^a·(stuff) outside Ferudun's excluded families, e.g. non-split or nilpotent-by-non-abelian structures and 3-groups of order 3^10 to 3^11.
  - (ii) j = 34 and j = 64.
  - (iii) a uniform family for even j, which would solve the problem.
- Ferudun's work is unrefereed and AI-assisted. Its certificates should be re-verified before anyone relies on them.
- I was unable to access GroupNames, or GAP SmallGroups locally (GAP is not installed).
