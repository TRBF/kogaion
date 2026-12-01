# Verification report (V1) -- attempts/01-huang-reduction.md

## Statement fidelity: MATCHES (for the "polynomially related" / any-decent-lower-bound form)
The proof uses exactly the MO 31482 setting: Z^d, neighbours = unit lattice distance (2d neighbours), origin red,
some blue point b_i e_i (b_i != 0) on each axis, s(C) = max_x s_x(C). Conclusion s(C) >= (d/2)^{1/4} holds for all d >= 1
with no extra assumption (no min-width, no finiteness). It does NOT give Aaronson's example target k*sqrt(d), and the attempt says so.

## Step-by-step check
- Step 0 (WLOG b_i > 0): reflection x_i -> -x_i is a lattice-graph automorphism fixing 0 and the axis; preserves s and nontriviality. Correct.
  (Also unnecessary: tau^{-b}-1 = -tau^{-b}(tau^b-1) handles negative b directly.)
- Step 1: G(0)=+1, G(e_i)=F(b_i e_i)=-1, so s_0(G)=d, bs(G)>=d; Nisan-Szegedy bs <= 2 deg^2 gives deg G >= sqrt(d/2).
  The direct symmetrisation + Ehlich-Zeller/Rivlin-Cheney computation (n=d, b1=-1, b2=1, c=2, xi in (0,1) subset [0,d]) gives sqrt(2d/4)=sqrt(d/2). Correct. G non-constant so D>=1, S nonempty.
- Step 2: 2^d hatG(S) = sum_w sum_{U subset S} (-1)^{|U|} G(1_U,w) = (-1)^{|S|} sum_w CornerDiff_S F(a(w)). Signs checked. Nonzero sum => some slice w nonzero (this is exactly the "average over the coordinates outside S" issue -- handled correctly).
  Telescoping prod_{i in S}(tau_i^{b_i}-1) = prod(tau_i-1) prod(sum_{t<b_i} tau_i^t), commuting shifts; evaluated at a gives sum over t in prod[0,b_i-1] of unit mixed differences at a+t. Correct.
- Step 3: (Delta_S F)(x) = sum_U (-1)^{|S\U|} g(1_U) = (-1)^m 2^m hat g(S) != 0, and S is the full variable set of g, so deg g = m. Correct.
- Step 4: Huang (Annals 2019) Theorem 1.2: for every Boolean f, s(f) >= sqrt(deg f). Correctly quoted; applies to g.
- Step 5: cube edges of x+{0,1}^S are unit lattice edges, distinct coordinates give distinct neighbours, so s_y(C) >= s_u(g) >= sqrt(m) >= (d/2)^{1/4}. Correct (sqrt(sqrt(d/2)) = (d/2)^{1/4}; integer ceiling only helps).
- Edge cases: d=1 gives s>=1 trivially fine; all b_i=+-1 reduces to Huang on the cube Q_d directly (consistent).

## Independent computation
Wrote a fresh script (/tmp/v.py, not the attempt's code): random colourings with b_i in {+-1,+-2,+-3} (including NEGATIVE b_i, without reflecting), d=2..5, 300 trials each:
checked deg G >= sqrt(d/2), and that some unit cube on the top-coefficient support S, within the bounding box, has nonzero mixed difference. All passed.

## Issues found
1. Step 1 / Remark: the d^{1/4} variant relies on Tal's bs <= deg^2; the main theorem does not. Severity: MINOR (correctly flagged as secondary).
2. Novelty/status not verified here: the argument is short and uses only Huang + Nisan-Szegedy + a telescoping identity; it is plausible that this observation is already known post-2019 (e.g. in Aaronson's or others' follow-up writing). Not a correctness issue. Severity: MINOR (literature check needed before claiming "settled").
3. Step 0 is presented as needed but is not; no harm. Severity: MINOR (cosmetic).

No FATAL or GAP-level issues found.

## Verdict: CORRECT
## Confidence: high (~90%). Every step is elementary and was checked line by line, including signs; the cited theorems
(Huang Thm 1.2, Nisan-Szegedy bs<=2deg^2 / Lemma 3.8) are quoted with correct hypotheses and constants; the key reduction
(corner Fourier coefficient -> nonzero unit-cube mixed difference) was re-verified numerically with an independent script
including negative b_i. Residual uncertainty is about novelty, not validity.
