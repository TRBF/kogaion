# Formalization report: lattice sensitivity of nontrivial 2-colourings of Z^d

Result formalized: every nontrivial red/blue colouring C of Z^d has a lattice point x with
d <= 3 * s_x(C)^4, i.e. s(C) >= (d/3)^{1/4}. More precisely s(C) >= sqrt(|S|) for every coordinate
set S with a nonzero top (Möbius) coefficient of the corner function.

**Constant.** The attempt claims (d/2)^{1/4}, which uses Nisan–Szegedy (deg >= sqrt(d/2)). Here the
bound is (d/3)^{1/4}, because I proved my own Nisan–Szegedy-type lemma, deg >= sqrt(d/3). The proof
uses Lagrange interpolation at the quadratic nodes m*j^2 together with Minsky–Papert
symmetrisation. Mathlib does not have the Ehlich–Zeller/Markov inequality, so this replaces it.
It is still a polynomial lower bound of the same order, d^{1/4}. **Nothing is assumed.** Both
Nisan–Szegedy (in the weaker form) and Huang's theorem are proved; neither is a hypothesis or a
sorry.

## Lean statement (verbatim) + mapping to informal statement

File `OpenProblems/LatticeSensitivity.lean` (copied here as `LatticeSensitivity.lean`):

```lean
abbrev Pt (d : ℕ) := Fin d → ℤ

def LatticeAdj {d : ℕ} (x y : Pt d) : Prop := ∑ i, (x i - y i) ^ 2 = 1

def NontrivialColoring {d : ℕ} (C : Pt d → Bool) : Prop :=
  C 0 = false ∧ ∀ i : Fin d, ∃ b : ℤ, b ≠ 0 ∧ C (Pi.single i b) = true

noncomputable def sens {d : ℕ} (C : Pt d → Bool) (x : Pt d) : ℕ :=
  {y : Pt d | LatticeAdj x y ∧ C y ≠ C x}.ncard

theorem lattice_sensitivity_lower_bound {d : ℕ} (C : Pt d → Bool) (hC : NontrivialColoring C) :
    ∃ x : Pt d, d ≤ 3 * sens C x ^ 4

theorem lattice_sensitivity_lower_bound_rpow {d : ℕ} (C : Pt d → Bool)
    (hC : NontrivialColoring C) :
    ∃ x : Pt d, ((d : ℝ) / 3) ^ ((1 : ℝ) / 4) ≤ sens C x

-- s(C) ≥ √(deg G) form (G = ±1 corner function for ANY axis steps b):
theorem sens_ge_sqrt_of_corner_coeff {d : ℕ} (C : Pt d → Bool) (b : Fin d → ℤ)
    (S : Finset (Fin d)) (hS : mob (fun U => sgn (C (vec b U))) S ≠ 0) :
    ∃ x : Pt d, Real.sqrt (#S : ℝ) ≤ sens C x
```
where `vec b U = ∑_{i∈U} b_i e_i`, `sgn false = 1`, `sgn true = -1`,
`mob g S = ∑_{U⊆S} (-1)^{|S|-|U|} g U`.

Mapping:
- Z^d is `Pt d = Fin d → ℤ`.
- "Neighbours = Euclidean distance 1" is `LatticeAdj x y := ∑ (x i - y i)^2 = 1`.
- Two-colouring red/blue is `C : Pt d → Bool`, with `false` = red and `true` = blue.
- "Origin red; each axis through the origin contains a blue point" is `NontrivialColoring`.
  `Pi.single i b` is the point b·e_i. The condition b ≠ 0 already follows from C 0 = red, but it is
  kept to match the original wording.
- s_x(C) is `sens C x`, the `ncard` of the set of neighbours with a different colour. This set is
  proved finite (`finite_neighbours`), so `ncard` really is its size.
- "s(C) = max_x s_x(C) >= k" is `∃ x, k ≤ sens C x`. The two are equivalent because the values are
  natural numbers.
- Conclusion: `d ≤ 3 s^4`, equivalently `s ≥ (d/3)^{1/4}` (the rpow version). This answers the
  polynomial form of Aaronson's question. It does not reach the k*sqrt(d) target; neither does the
  informal proof.

Proof structure. All files are under `lean/OpenProblems/OpenProblems/`; copies are in this
directory.
- `LatticeSensitivity/HuangArchive.lean`: a verbatim copy of Mathlib `Archive/Sensitivity.lean`
  (Barton–Commelin–Han–Hughes–Lewis–Massot), containing `Sensitivity.huang_degree_theorem`. The
  mathlib `Archive` is present in `.lake/packages/mathlib/Archive` but is not built or importable
  as a dependency library, so I copied the file into the project. It compiles unchanged.
- `LatticeSensitivity/HuangCorollary.lean` (Gotsman–Linial step): `huang_full_degree`. If
  `∑_p χ(p) sgn(g p) ≠ 0` on Q_m, then some p has m ≤ s_p(g)^2. The proof finds a ±-class of size
  ≥ 2^{m-1}+1, applies Huang, and turns adjacency inside the class into sensitive coordinates.
- `LatticeSensitivity/Mobius.lean`:
  - `mob`, `mob_insert`, and Möbius inversion `mob_inv`.
  - Lattice mixed differences `mdiff`, with `mdiff_insert` and `mdiff_shift_sub`.
  - **Telescoping lemma** `exists_unit_mdiff_ne_zero`: a nonzero mixed difference with arbitrary
    integer steps b (any signs, no WLOG needed) implies a nonzero unit mixed difference over the
    same S at some lattice point. The proof is by induction on S plus a discrete
    "nonconstant ⇒ nonzero unit step" lemma on ℤ.
- `LatticeSensitivity/Factorial.lean`:
  - `prod_ratio_le_two`: ∏_{k∈[1,D]\{j}} k²/|j²-k²| = 2(D!)²/((D-j)!(D+j)!) ≤ 2.
  - The Weierstrass product inequality.
  - ∑_{k=1}^D 1/k² ≤ 2 - 1/D.
- `LatticeSensitivity/NisanSzegedy.lean`:
  - Symmetrisation `avg_eq`: the slice average at level k is ∑_T mob(T)·binom(k,|T|)/binom(d,|T|).
    The proof uses superset counting and `Nat.choose_mul`.
  - Lagrange identity `eval_one_eq` at the nodes m j², with explicit weight bounds `lag_zero_ge` and
    `abs_lag_le`.
  - `ns_bound`: if G: 𝒫([d]) → [-1,1] has G ∅ = 1, G {i} = -1, and every Möbius coefficient of
    order > D vanishes, then d ≤ 3 D².
- `LatticeSensitivity.lean`: the definitions, the unit-cube transfer `unit_cube_sens`, and the main
  theorems. In `unit_cube_sens`, a bijection Q_|S| ≃ 𝒫(S) via `orderEmbOfFin` gives "mixed
  difference = ±∑ χ·sgn", and flipped vertices map injectively to differently coloured lattice
  neighbours.

## Build status: `lake build` / `lake env lean` output summary
- `lake build` (whole `OpenProblems` lib; `import OpenProblems.LatticeSensitivity` is added to
  `OpenProblems.lean`): **Build completed successfully (4695 jobs)**. There are no errors. The
  warnings are deprecations (`if_pos`/`if_neg`/`if_true`), one unused `congr 1`, and the
  "module system" import notices.
- `lake env lean PrintAxioms.lean`: OK.
- The build ran with ≤ 4 cores. The machine is heavily loaded (7 GB RAM, load about 75), so each
  file takes 1–7 min wall time.

## #print axioms output (verbatim)
```
'LatticeSensitivity.lattice_sensitivity_lower_bound' depends on axioms: [propext, Classical.choice, Quot.sound]
'LatticeSensitivity.lattice_sensitivity_lower_bound_rpow' depends on axioms: [propext, Classical.choice, Quot.sound]
'LatticeSensitivity.sens_ge_sqrt_of_corner_coeff' depends on axioms: [propext, Classical.choice, Quot.sound]
'LatticeSensitivity.unit_cube_sens' depends on axioms: [propext, Classical.choice, Quot.sound]
'LatticeSensitivity.ns_bound' depends on axioms: [propext, Classical.choice, Quot.sound]
'LatticeSensitivity.huang_full_degree' depends on axioms: [propext, Classical.choice, Quot.sound]
'LatticeSensitivity.exists_unit_mdiff_ne_zero' depends on axioms: [propext, Classical.choice, Quot.sound]
'LatticeSensitivity.prod_ratio_le_two' depends on axioms: [propext, Classical.choice, Quot.sound]
'Sensitivity.huang_degree_theorem' depends on axioms: [propext, Classical.choice, Quot.sound]
```
No `native_decide`, no `Lean.ofReduceBool`, no new axioms.

## sorry count: 0

## Blockers (if any)
None for the stated theorem. Remaining differences from the informal claim:
1. **Constant:** I prove (d/3)^{1/4} instead of (d/2)^{1/4}.
   - Getting √(d/2) needs the sharp Ehlich–Zeller / Rivlin–Cheney inequality: a polynomial with
     |q| ≤ 1 at the integers 0..n and |q'| ≥ c has degree ≥ √(cn/(c+2)).
   - That in turn needs Markov's inequality |p'| ≤ deg² ‖p‖ on an interval. Neither is in Mathlib.
   - Estimated effort: 1–2 weeks of focused work (Markov via Chebyshev extremality or the
     Lagrange/Bernstein route, then Ehlich–Zeller).
2. Tal's bs ≤ deg² (which would give d^{1/4} with constant 1) is not formalized.
