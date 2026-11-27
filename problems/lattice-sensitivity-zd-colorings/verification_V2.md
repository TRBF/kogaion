# Verification report (V2, independent) -- attempts/01-huang-reduction.md

## Statement fidelity: PARTIAL, and honestly labelled as such
MO 31482 asks for "any decent lower bound on s(C) in terms of d", giving s(C) >= k sqrt(d) as an example.
The attempt proves s(C) >= (d/2)^{1/4} (and >= d^{1/4} if Tal's bs <= deg^2 is used) for every nontrivial
colouring C of Z^d. Definitions match the source exactly: neighbours at Euclidean distance 1, origin red,
a blue point on each of the d axes (b_i in Z\{0}, either sign), s(C) = max over x in Z^d. Nothing is
assumed about the colouring being finite or about the size of the b_i. This is a polynomial ("decent")
bound, not the sqrt(d) example, and the attempt says so.

## (A) Rewrite from scratch (every step reconstructed; no gap found)
Write F: Z^d -> {+1,-1}. Pick blue axis points b_i e_i.
0. The reflection x_i -> -x_i is a graph automorphism of Z^d that fixes 0 and maps axis i to itself,
   so WLOG b_i >= 1. (Without the reflection one can use tau^{b} - 1 = -tau^{b}(tau^{-b} - 1) for b < 0.)
1. G(z) = F(sum z_i b_i e_i) on {0,1}^d has G(0) = +1 and G(e_i) = -1 for all i, so s_0(G) = d and
   bs(G) >= d. Nisan-Szegedy (Comput. Complexity 4 (1994), proof of bs(f) <= 2 deg(f)^2 by
   Minsky-Papert symmetrisation and the Ehlich-Zeller/Rivlin-Cheney lemma, deg q >= sqrt(cn/(c+b2-b1))
   with c=2, n=d, b2-b1=2) gives D := deg G >= sqrt(d/2). I re-derived the symmetrisation: q(0)=1,
   q(1)=avg_i G(e_i) = -1 and |q(k)| <= 1 on 0..d. Correct.
2. Pick S with |S| = D and hat G(S) != 0. Then 2^d hat G(S) = sum_z G(z)(-1)^{|z_S|}
   = (-1)^{|S|} sum_{w in {0,1}^{S^c}} [prod_{i in S}(tau_i^{b_i} - 1) F](a(w)), where a(w) = sum_{j notin S} w_j b_j e_j.
   (Expanding the product gives sum_U (-1)^{|S\U|} tau^{sum_U b_i e_i}.) Coordinates outside S are just
   frozen at 0 or b_j. So some a = a(w) has a nonzero corner difference.
   The shifts commute and tau^b - 1 = (tau - 1)(1 + ... + tau^{b-1}), so
   [prod_S (tau_i^{b_i}-1)F](a) = sum_{t in prod_S [0,b_i-1]} (Delta_S F)(a + t), with
   Delta_S = prod_S (tau_i - 1). The sum is finite, so some x = a + t has (Delta_S F)(x) != 0.
3. g(u) = F(x + sum_{i in S} u_i e_i) on {0,1}^S satisfies (Delta_S F)(x) = (-1)^{|S|} 2^{|S|} hat g(S) != 0,
   so deg g = |S| = D >= 1.
4. Huang, Ann. Math. 190 (2019), Thm 1.2: s(f) >= sqrt(deg f) for every Boolean f. So s_u(g) >= sqrt(D) for some u.
5. y = x + u is a lattice point, and its cube-neighbours y +- e_j (j in S) are distinct lattice neighbours.
   So s_y(C) >= s_u(g) >= sqrt(D) >= (d/2)^{1/4}.
Every step goes through. No hidden finiteness, independence, or size assumption on b_i is used.
The bound does not depend on k (the |b_i|), since b_i only sets how many terms the telescoping sum has.
There is no circularity: Huang is applied only to an honest Boolean function on a unit subcube.

## (B) Numerical attack (verification_compute/V2/check.py)
The script follows the construction literally: reflection, G, Walsh-Hadamard degree, and EVERY
top-degree S (not just one). For each S it checks the Step-2 identity exactly against hat G(S), finds w,
checks the telescoping identity L1 exactly, finds x, checks that g has full degree, checks Huang on g,
checks the transfer s_y(C) >= s_u(g), and checks the global s(C) >= sqrt(deg G), with sensitivity
computed on the box plus a red border.
Families: random, sparse random, unions of half-spaces (OR), linear thresholds, and Boppana-style lifts
f(1[x_i in T_i]) with Rubinstein-like grouped f. d = 2..6, b_i in {+-1..+-4} with random signs.
Seeds 1 and 2: 4312 (colouring, S) step-checks in total, with ZERO assertion failures. The minimum
deg G / sqrt(d) was 1.155. The minimum slack s(C) - sqrt(deg G) was 0.586. A seed-3 run was still going when
this report was written.

## (C) Vacuity and triviality
- s(C) >= 1 is trivial: there is a colour change along axis 1 between 0 and b_1 e_1. Because s is an integer,
  the theorem gives s >= ceil((d/2)^{1/4}). That is >= 2 for d >= 3 and >= 3 only for d >= 33.
  It grows to infinity, which is new compared with the lit_check claim that "no source proves
  s(C) -> infinity for arbitrary nontrivial colourings".
- It is genuinely uniform in the min-width k (see A.2).
- It sits far from the upper construction d = 2s^2 - s (that gap is d <= 2s^4 versus d ~ 2s^2), as the attempt states.

## Issues found
1. (MINOR) The headline "with Tal, s >= d^{1/4}" relies on Tal's bs <= deg^2, which the author did not re-check.
   The main theorem correctly uses only Nisan-Szegedy. Tal's result (ITCS 2013) is a known published bound.
2. (MINOR) Step 0 is not needed: negative b_i can be handled directly. This does not affect correctness.
3. (MINOR / context) The attempt's own compute (560 trials) is only a sanity check. The real support is
   the algebra, which I re-derived.
4. (NOT A PROOF ISSUE, flag) Novelty and status. lit_check.md records domotorp (2019-07-03) saying the
   question was still open after Huang. The argument is short and a corollary of Huang plus Nisan-Szegedy,
   so a literature search specifically for "degree" / "mixed difference" lattice arguments is
   recommended before claiming novelty. That does not affect mathematical correctness.

## Verdict: CORRECT (as a proof of s(C) >= (d/2)^{1/4}; the k*sqrt(d) form is NOT proved and not claimed)
## Confidence: high (~90%)
Every step was re-derived independently. The two cited theorems (Nisan-Szegedy bs <= 2deg^2 and
Huang s >= sqrt(deg)) are used exactly within their hypotheses. The two non-trivial identities
(the Fourier/corner-difference identity and the telescoping identity) were checked exactly in more
than 4000 instances, including negative b_i and proper subsets S. The remaining risk is only that a
standard citation is misremembered. Both are textbook-level statements.
