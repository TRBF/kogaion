# Lean statement-fidelity check: lattice_sensitivity_lower_bound

## Statement fidelity: MATCHES
Lean (from `#check`, freshly elaborated):
  lattice_sensitivity_lower_bound : ∀ {d : ℕ} (C : Pt d → Bool),
    NontrivialColoring C → ∃ x, d ≤ 3 * sens C x ^ 4

Comparison with Aaronson (MO 31482) and Boppana's Conjecture 1 (arXiv:1207.1824):
"There exist constants c and k such that for all non-trivial colorings C, d ≤ c · s(C)^k."

1. Lattice and dimension. `Pt d = Fin d → ℤ`, so this is ℤ^d and `d` is the dimension.
2. Neighbours. `LatticeAdj x y := ∑ i, (x i - y i)^2 = 1` over ℤ. The terms are nonnegative integer
   squares that sum to 1, so exactly one coordinate differs, and it differs by ±1. Euclidean
   distance 1 means sqrt(∑ ...) = 1, which is equivalent. Exact match.
3. Nontriviality. `C 0 = false ∧ ∀ i, ∃ b ≠ 0, C (Pi.single i b) = true`, with false = red and
   true = blue. "Origin red, and each of the d axes through the origin has a blue point" means
   exactly this. Either sign of b is allowed. b ≠ 0 is redundant because C 0 = false. Exact match.
4. Sensitivity. `sens C x = {y | LatticeAdj x y ∧ C y ≠ C x}.ncard`. `finite_neighbours` proves the
   neighbour set is finite (it is a subset of a product of Icc intervals). So ncard is the true
   count. Also, ncard = 0 on an infinite set would only make the theorem harder to prove, not
   weaker. Exact match for s_x(C).
5. Direction of the quantifier. s(C) = max_x s_x(C). The max exists because s_x ≤ 2d.
   - (⇒) If ∃x with d ≤ 3 s_x^4, then d ≤ 3 s(C)^4, since s(C) ≥ s_x.
   - (⇐) Take x attaining the max.
   So the Lean statement is equivalent to "d ≤ 3·s(C)^4", not weaker.
6. Degenerate case d = 0. ℤ^0 is a point and the claim 0 ≤ ... is trivial. This is consistent with
   the informal statement.
7. Quantifiers. The theorem holds for all d and all colourings C with no extra hypotheses (no
   finiteness, periodicity, or "d large" assumption). Fixing c = 3, k = 4 instantiates the
   existential in Conjecture 1.

## Supporting components
- HuangArchive.lean: `diff` against `.lake/packages/mathlib/Archive/Sensitivity.lean` is EMPTY,
  i.e. a byte-identical copy. The mathlib checkout is at the pinned rev
  31ce06eaadf4a200c0e1407c5f10953cf606b8f8, and `git diff HEAD -- Archive/Sensitivity.lean` is
  clean. The theorem statement is the real Mathlib one:
  `huang_degree_theorem (H : Set (Q m.succ)) (hH : Card H ≥ 2^m + 1) : ∃ q ∈ H, √(m+1) ≤ Card (H ∩ q.adjacent)`.
  The `set_option backward.isDefEq.respectTransparency false` lines come from upstream.
- ns_bound: G : Finset (Fin d) → ℝ, with |G U| ≤ 1, G ∅ = 1, G {i} = -1, and mob G T = 0 for |T| > D.
  The conclusion is d ≤ 3 D². This is a self-contained, standard-shape degree bound. None of the
  hypotheses mentions d versus D, so the conclusion is not smuggled in. In the main proof every
  hypothesis is discharged from NontrivialColoring and from the choice of S as a maximum-size
  nonzero Möbius coefficient (S = ∅ is a witness because G ∅ = 1).
- `mob`, `sgn`, `chi`, `flip`, `vec`, `mdiff`: plain definitions with no axioms or opaque items.
- The project copies under problems/.../lean/ are identical (`diff -r`) to the built sources.
- All .olean files are newer than their sources.

## Axioms (fresh `lake env lean` run)
'LatticeSensitivity.lattice_sensitivity_lower_bound' depends on axioms: [propext, Classical.choice, Quot.sound]
'LatticeSensitivity.lattice_sensitivity_lower_bound_rpow' depends on axioms: [propext, Classical.choice, Quot.sound]
'LatticeSensitivity.sens_ge_sqrt_of_corner_coeff' depends on axioms: [propext, Classical.choice, Quot.sound]
'LatticeSensitivity.ns_bound' depends on axioms: [propext, Classical.choice, Quot.sound]
'LatticeSensitivity.huang_full_degree' depends on axioms: [propext, Classical.choice, Quot.sound]
'Sensitivity.huang_degree_theorem' depends on axioms: [propext, Classical.choice, Quot.sound]

## Grep (sorry/admit/axiom/native_decide/implemented_by/extern/unsafe/opaque)
No hits in code. The only "sorry" is the docstring word "sorry-free". The only set_option is the
upstream respectTransparency line in the verbatim Mathlib copy.

## Issues found
1. MINOR: The constant is 3, not the 2 of the informal writeup. This does not matter for
   Conjecture 1, whose constants are existential.
2. MINOR: s(C) is not defined in Lean. It is replaced by "∃ x, ... sens C x", which is equivalent
   as argued in point 5.

## Verdict: FAITHFUL
Exact informal statement formally proved: for every d ≥ 0 and every red/blue colouring C of ℤ^d
with the origin red and a blue point on each coordinate axis, some lattice point x has
d ≤ 3·s_x(C)^4. Equivalently s(C) ≥ (d/3)^{1/4}, i.e. Boppana's Conjecture 1 holds with c = 3,
k = 4. The axioms are standard only.

## Confidence: high (~97%)
Definitions were checked by `#print`, the statement by `#check`, the Huang file by a byte diff,
and the axioms by a fresh run. Residual risk: only the reading of Boppana's TeX for the
conjecture wording. That was quoted by the earlier verifier; arXiv's abstract page does not show
it.
