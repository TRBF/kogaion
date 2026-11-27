import Mathlib.Algebra.BigOperators.Group.Finset.Powerset
import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.Algebra.Ring.Int.Defs
import Mathlib.Data.Int.Basic
import Mathlib.Tactic.Ring
import Mathlib.Tactic.Abel

/-!
# Möbius coefficients on the Boolean lattice and lattice mixed differences

* `mob g S = ∑_{U ⊆ S} (-1)^{|S|-|U|} g U` (top multilinear coefficient of `g` restricted to
  the subcube of subsets of `S`; equals `± 2^{|S|}` times the Fourier coefficient when `S` is the
  whole ground set).
* `mob_inv` : Möbius inversion `∑_{T ⊆ U} mob g T = g U`.
* `mdiff F b S a` : the mixed difference of `F : ℤ^d → R` at `a` with step `b i` in direction `i`
  for `i ∈ S`.
* `exists_unit_mdiff_ne_zero` (telescoping lemma L1/L2): if a coarse mixed difference
  (arbitrary integer steps `b`) is nonzero somewhere, then the *unit* mixed difference on the same
  coordinate set `S` is nonzero at some lattice point.
-/

namespace LatticeSensitivity

open Finset

section Mobius

variable {α R : Type*} [CommRing R]

/-- Möbius coefficient (top mixed difference) of `g` on the subcube `𝒫 S`. -/
def mob (g : Finset α → R) (S : Finset α) : R :=
  ∑ U ∈ S.powerset, (-1) ^ (S.card - U.card) * g U

theorem mob_congr {g g' : Finset α → R} {S : Finset α} (h : ∀ U ⊆ S, g U = g' U) :
    mob g S = mob g' S := by
  unfold mob
  refine Finset.sum_congr rfl fun U hU => ?_
  rw [h U (Finset.mem_powerset.mp hU)]

theorem mob_sub (g g' : Finset α → R) (S : Finset α) :
    mob (fun U => g U - g' U) S = mob g S - mob g' S := by
  unfold mob
  rw [← Finset.sum_sub_distrib]
  refine Finset.sum_congr rfl fun U _ => ?_
  ring

@[simp] theorem mob_empty (g : Finset α → R) : mob g ∅ = g ∅ := by
  simp [mob]

theorem mob_insert [DecidableEq α] (g : Finset α → R) {S : Finset α} {i : α} (hi : i ∉ S) :
    mob g (insert i S) = mob (fun V => g (insert i V)) S - mob g S := by
  unfold mob
  rw [Finset.sum_powerset_insert hi, Finset.card_insert_of_notMem hi, sub_eq_add_neg,
    add_comm, ← Finset.sum_neg_distrib]
  congr 1
  · refine Finset.sum_congr rfl fun U hU => ?_
    have hUS : U ⊆ S := Finset.mem_powerset.mp hU
    have hiU : i ∉ U := fun h => hi (hUS h)
    rw [Finset.card_insert_of_notMem hiU]
    congr 2
    omega
  · refine Finset.sum_congr rfl fun U hU => ?_
    have hUS : U.card ≤ S.card := Finset.card_le_card (Finset.mem_powerset.mp hU)
    rw [show S.card + 1 - U.card = (S.card - U.card) + 1 by omega, pow_succ]
    ring

/-- Möbius inversion on the Boolean lattice. -/
theorem mob_inv [DecidableEq α] (U : Finset α) :
    ∀ g : Finset α → R, ∑ T ∈ U.powerset, mob g T = g U := by
  induction U using Finset.induction_on with
  | empty => intro g; simp
  | @insert i U hi ih =>
    intro g
    rw [Finset.sum_powerset_insert hi]
    have h2 : ∀ T ∈ U.powerset, mob g (insert i T) = mob (fun V => g (insert i V)) T - mob g T :=
      fun T hT => mob_insert g (fun h => hi (Finset.mem_powerset.mp hT h))
    rw [Finset.sum_congr rfl h2, Finset.sum_sub_distrib, ih g, add_sub_cancel, ih]

end Mobius

section Lattice

variable {d : ℕ} {R : Type*} [CommRing R]

/-- `vec b U` = `∑_{i ∈ U} b i • e_i`. -/
def vec (b : Fin d → ℤ) (U : Finset (Fin d)) : Fin d → ℤ := fun j => if j ∈ U then b j else 0

@[simp] theorem vec_empty (b : Fin d → ℤ) : vec b ∅ = 0 := by
  funext j; simp [vec]

theorem vec_insert (b : Fin d → ℤ) {U : Finset (Fin d)} {i : Fin d} (hi : i ∉ U) :
    vec b (insert i U) = vec b U + Pi.single i (b i) := by
  funext j
  by_cases hj : j = i
  · subst hj; simp [vec, hi]
  · simp [vec, hj]

/-- Mixed difference of `F` at `a` over the coordinate set `S` with steps `b`:
`∑_{U ⊆ S} (-1)^{|S \ U|} F (a + ∑_{i ∈ U} b_i e_i)`. -/
def mdiff (F : (Fin d → ℤ) → R) (b : Fin d → ℤ) (S : Finset (Fin d)) (a : Fin d → ℤ) : R :=
  mob (fun U => F (a + vec b U)) S

@[simp] theorem mdiff_empty (F : (Fin d → ℤ) → R) (b : Fin d → ℤ) (a : Fin d → ℤ) :
    mdiff F b ∅ a = F a := by
  simp [mdiff]

theorem mdiff_insert (F : (Fin d → ℤ) → R) (b : Fin d → ℤ) {S : Finset (Fin d)} {i : Fin d}
    (hi : i ∉ S) (a : Fin d → ℤ) :
    mdiff F b (insert i S) a =
      mdiff (fun y => F (y + Pi.single i (b i)) - F y) b S a := by
  unfold mdiff
  rw [mob_insert _ hi, ← mob_sub]
  refine mob_congr fun U hU => ?_
  have hiU : i ∉ U := fun h => hi (hU h)
  simp only [vec_insert b hiU, add_assoc]

theorem mdiff_shift_sub (F : (Fin d → ℤ) → R) (c : Fin d → ℤ) (S : Finset (Fin d))
    (v a : Fin d → ℤ) :
    mdiff (fun y => F (y + v) - F y) c S a = mdiff F c S (a + v) - mdiff F c S a := by
  unfold mdiff
  rw [← mob_sub]
  refine mob_congr fun U _ => ?_
  congr 1
  abel_nf

/-- A function `ℤ → R` with `H b ≠ H 0` has a nonzero unit increment somewhere. -/
theorem exists_step_ne {M : Type*} (H : ℤ → M) {b : ℤ} (hb : H b ≠ H 0) :
    ∃ t : ℤ, H (t + 1) ≠ H t := by
  by_contra hcon
  push Not at hcon
  have key : ∀ n : ℤ, H n = H 0 := by
    intro n
    induction n using Int.induction_on with
    | zero => rfl
    | succ n ih => rw [hcon]; exact ih
    | pred n ih => rw [← ih, ← hcon (-(n : ℤ) - 1)]; congr 1; ring
  exact hb (key b)

/-- **Telescoping lemma.** If the mixed difference of `F` over `S` with arbitrary integer steps
`b` is nonzero at some point, then the *unit* mixed difference over `S` is nonzero at some
lattice point. -/
theorem exists_unit_mdiff_ne_zero (b : Fin d → ℤ) (S : Finset (Fin d)) :
    ∀ (F : (Fin d → ℤ) → R) (a : Fin d → ℤ), mdiff F b S a ≠ 0 →
      ∃ x : Fin d → ℤ, mdiff F 1 S x ≠ 0 := by
  induction S using Finset.induction_on with
  | empty => intro F a h; exact ⟨a, by simpa using h⟩
  | @insert i S hi ih =>
    intro F a h
    rw [mdiff_insert F b hi] at h
    obtain ⟨x, hx⟩ := ih _ a h
    rw [mdiff_shift_sub] at hx
    -- `H t := mdiff F 1 S (x + t e_i)`
    set H : ℤ → R := fun t => mdiff F 1 S (x + Pi.single i t) with hH
    have hb : H (b i) ≠ H 0 := by
      simp only [hH, Pi.single_zero, add_zero]
      exact sub_ne_zero.mp hx
    obtain ⟨t, ht⟩ := exists_step_ne H hb
    refine ⟨x + Pi.single i t, ?_⟩
    rw [mdiff_insert F 1 hi, mdiff_shift_sub]
    simp only [hH] at ht
    have : x + Pi.single i (t + 1) = x + Pi.single i t + Pi.single i ((1 : Fin d → ℤ) i) := by
      funext j
      by_cases hj : j = i
      · subst hj; simp [add_assoc]
      · simp [hj]
    rw [← this]
    exact sub_ne_zero.mpr ht

end Lattice

end LatticeSensitivity
