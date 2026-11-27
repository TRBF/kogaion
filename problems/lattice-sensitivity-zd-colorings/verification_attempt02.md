# Verification of attempt 02 (dual derivation + small-r certificates). Verifier, 2026-11-27

# Verification report
## Statement fidelity: MATCHES (for the polynomial form). Proves Boppana's Conjecture 1 as stated; does NOT prove Aaronson's example k*sqrt(d) (and the writeup says so).
The theorem proved is: every nontrivial colouring (origin red, a blue point on each axis, nothing else) satisfies d <= 2 r(C)^4 <= 2 s(C)^4.
Boppana arXiv:1207.1824 (TeX source, line 115), verbatim:
  "Conjecture 1 (Aaronson). There exist constants c and k such that for all non-trivial colorings C, d <= c * s(C)^k."
It is the only lattice conjecture in the paper. The other one is Conjecture 2 (Nisan–Szegedy): "There exist constants c and k such that for all Boolean functions f, bs(f) <= c * s(f)^k". Huang proved that one; we do not claim it.
Conjecture 1 has exactly the form "d <= c s^k" with unspecified constants, and c = 2, k = 4 settles it. Boppana's definition of non-trivial (origin red, at least one blue point on each of the d axes) is the same as Aaronson's.

## (1) Dual derivation: CORRECT
- Step 1. At eps in {0,1}^S, the Boolean neighbour eps xor e_i corresponds to the lattice neighbour of x+eps along axis i, and different i give different axes. So s(f_{x,S}, eps) <= r_{x+eps}(C) <= r(C). Huang (deg <= s^2, valid for every Boolean f) then gives deg f <= r^2. If |S| > r^2, the top Möbius coefficient vanishes, and that coefficient equals the unit mixed difference. OK.
- Step 2. M_T(a) = (prod_{i in T}(tau_i^{a_i} - 1) C)(0). For a_i > 0: tau^a - 1 = (tau - 1) sum_{t<a} tau^t. For a_i < 0: -(tau - 1) sum_{t=a}^{-1} tau^t. a_i = 0 gives the zero operator. The shifts commute, so the product is a signed sum of translates of Delta_T. OK.
- Step 3. c_T(g) = sum_{U subset T} (-1)^{|T\U|} g(1_U) = M_T(t). Möbius inversion is correct, so deg g <= r^2. Also g(0) = 0 and g(e_i) = 1. OK.
- Step 4. Nisan–Szegedy gives bs <= 2 deg^2 for every Boolean f, so d <= bs(g) <= 2 r^4. The inline Ehlich–Zeller computation (c = 1, b2 - b1 = 1, so sqrt(d/2)) is also correct.
- The r-refinement is genuine: r <= s because each axis counted in r_x contributes at least one differently coloured neighbour. Attempt 01's route also yields r, by the same Lemma D(b) argument: distinct j are distinct axes.
- Fresh randomised check (verification_compute/A02/dual_chain_check.py): random and slab colourings of [-2,2]^d, d = 3, 4, with random signed t_i. Checked deg g <= (max unit mixed order on the spanned box) <= (box axis-sensitivity)^2. 0 failures in 210 trials.
- Minor: attempt 02 says "Boppana writes s <= r <= 2s; correct is r <= s <= 2r". Confirmed: Boppana's TeX has "s(C) <= r(C) <= 2s(C)", which is a typo. Her 2^d blow-up (s(C') = r(C)) is correct, so min s = min r.

## (2) Small-r certificates: CORRECT
- Symmetrisation. A monomial y_T averages to C(j,|T|)/C(d,|T|) on the weight-j layer, which has degree |T| in j. So deg p <= deg g <= r^2. Also p(0) = g(0) = 0, p(1) = mean of g(e_i) = 1, and p(j) is in [0,1].
- Certificate logic. The divided difference of order D+1 on D+2 distinct nodes annihilates degree <= D. After normalising so that w_1 > 0: 0 = w_1 + sum_{j>=2} w_j p(t_j) >= w_1 + sum_{w_j<0} w_j. If the right side is positive we have a contradiction. This needs all nodes in [0,d], which holds for every d >= max node.
- Own exact code (verification_compute/A02/cert_check.py, Fractions):
  - D=4, nodes (0,1,2,5,9,11): w = (-1/990, 1/320, -1/378, 1/1440, -1/4032, 1/11880), sum 0, margin 1/4320. The hand check 1/320 - 1/378 - 1/4032 = 1/4320 is confirmed.
  - D=9, nodes (0,1,2,6,12,19,28,36,42,46,48): margin 227/25853459917824000 > 0. Confirmed.
  - Annihilation was tested on 200 random rational polynomials per case, and x^{D+1} is not annihilated.
  - Exhaustive search for D=1..4: the smallest top node admitting a certificate is 2, 4, 7, 11. So d*(1)=1, d*(2)<=3, d*(3)<=6, d*(4)<=10, matching the LP values.
- Tightness (tight_check.py): exact rational polynomials satisfying the relaxation exist for (D,d) = (4,10) and (9,47). So d*(4) = 10 and d*(9) = 47 exactly, and the degree method cannot do better.
- Conclusion confirmed: r <= 2 implies d <= 10, and r <= 3 implies d <= 47. Hence s >= r >= 3 for d >= 11 and s >= r >= 4 for d >= 48. Also r = 1 implies d <= 1.
- Table checks:
  - Upper bounds use Boppana Thm 3 (d = 2n^2 - n with r = n), the blow-up, and monotonicity under restriction to coordinate subspaces. The restriction keeps nontriviality and does not increase s or r.
  - The ranges 11–15 -> 3, 16–28 -> 3 or 4, 7–10 -> 2 or 3 are consistent.
  - Attempt 02's table omitted 29–47. The writeup now has 29–45 -> {3,4,5} and 46–47 -> 3..6.
  - The upper constructions themselves (Boppana Thm 3, Pálvölgyi d=6) were not re-verified here. They are cited.

## (3) Boppana's conjecture: SETTLED AS STATED (Conjecture 1, with c=2, k=4; c=1 with Tal).
Note that Boppana's Theorem 6 in the arXiv version reads "s >= alpha d^{1/k}, alpha = 1/e^2" (k = min-width). Its proof contains the intermediate bound (1/k)(d(k-1)!/e)^{1/k}, which the writeup quotes. That is accurate.

## (4) Tal: Proskurin arXiv:2101.08600 abstract states Tal's d^2(f) >= bs(f) and improves it to d^2(f) >= (sqrt(10)-2) bs(f). Attempt 02 quotes this correctly.

## Issues found
1. MINOR. Attempt 02's table skips d = 29..47. Fixed in the writeup.
2. MINOR. Boppana's "s <= r <= 2s" is reversed in her paper. Attempt 02 flags it correctly, and the writeup now states the correct order.
3. MINOR (framing). Neither attempt shows that min s(C) behaves differently from the degree relaxation for 7 <= d <= 10. The case stays open, and the writeup says so.
No FATAL or GAP issues found.

## Verdict: CORRECT (for Theorem A in the r-form, Theorem B, and the claim about Boppana's Conjecture 1)
## Confidence: high (~92%). Every step is elementary or a direct citation (Huang Thm 1.2, Nisan–Szegedy bs <= 2deg^2) with hypotheses trivially met. The certificates were recomputed exactly in fresh code, and the conjecture text was taken from the arXiv TeX source. Residual risk: novelty (handled separately) and the cited upper constructions.

## Writeup changes (writeup.tex)
- Abstract: added the r(C) form, a verbatim quote of Boppana's Conjecture 1 stating it is settled with c=2, k=4, and the small-d bounds.
- Context: added a verbatim quote of Conjecture 1, the statement that it is proved exactly as stated, and a note that Conjecture 2 (Nisan–Szegedy) was proved by Huang and is not claimed.
- Notation: defined axis-sensitivity r(C), r <= s <= 2r (correcting Boppana's typo), and the blow-up giving min s = min r.
- Theorem 1 and its proof: sharpened to s >= r >= (d/2)^{1/4}; Lemma D(b) now gives r_{y(u)} >= s_u(g_x).
- New Section "An independent second derivation, and exact small cases":
  - Lemma (Huang on every unit cube) and Lemma (scaled axis cubes have degree <= r^2).
  - The second proof.
  - The symmetrisation lemma and the divided-difference certificate lemma.
  - Proposition (r=1 implies d<=1; r<=2 implies d<=10; r<=3 implies d<=47) with explicit nodes, weights and margins.
  - A tightness note, and the table of m(d).
- Remarks (iii): small open cases updated to 7 <= d <= 10.
- Verification record: added a paragraph about this verification.
- Compiled with TEXINPUTS=/tmp/texin//: pdflatex (2 passes): 15 pages, 0 errors, 0 overfull boxes, no undefined references.
