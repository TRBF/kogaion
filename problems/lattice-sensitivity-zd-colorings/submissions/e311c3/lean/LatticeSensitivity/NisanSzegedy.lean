import OpenProblems.LatticeSensitivity.Mobius
import OpenProblems.LatticeSensitivity.Factorial
import Mathlib.LinearAlgebra.Lagrange
import Mathlib.RingTheory.Polynomial.Pochhammer
import Mathlib.Data.Nat.Choose.Basic
import Mathlib.Algebra.BigOperators.Field

/-!
# A Nisan–Szegedy type degree lower bound (self-contained, via Lagrange interpolation)

`ns_bound`: if `G : 𝒫([d]) → [-1,1]` has `G ∅ = 1`, `G {i} = -1` for all `i`, and all Möbius
coefficients `mob G T` with `|T| > D` vanish (i.e. the multilinear degree of `G` is `≤ D`), then
`d ≤ 3 D²`.

This replaces the Nisan–Szegedy bound `deg ≥ √(d/2)` (which uses the Ehlich–Zeller / Markov
inequality, absent from Mathlib) by the slightly weaker `deg ≥ √(d/3)`, proved by:
* Minsky–Papert symmetrisation (`avg_eq`): the slice averages `avg G k` are values at `k` of a
  real polynomial of degree `≤ D`;
* Lagrange interpolation at the quadratic nodes `m j²`, `j = 0..D`, `m = ⌊d / D²⌋`, which
  expresses `q(1)` through `q(0)` and values at the other nodes with explicit weights
  (`lag`), bounded by elementary factorial estimates (`prod_ratio_le_two`).
-/

namespace LatticeSensitivity

open Finset Polynomial

section Interp

/-- The interpolation nodes `m k²`. -/
def node (m : ℝ) (k : ℕ) : ℝ := m * (k : ℝ) ^ 2

/-- Value at `1` of the `j`-th Lagrange basis polynomial for the nodes `node m k`, `k ≤ D`. -/
noncomputable def lag (m : ℝ) (D j : ℕ) : ℝ :=
  ∏ k ∈ (range (D + 1)).erase j, (1 - node m k) / (node m j - node m k)

theorem node_injOn (m : ℝ) (D : ℕ) (hm : 0 < m) :
    Set.InjOn (node m) (range (D + 1) : Set ℕ) := by
  intro a _ b _ h
  simp only [node] at h
  have h2 : (a : ℝ) ^ 2 = (b : ℝ) ^ 2 := mul_left_cancel₀ hm.ne' h
  have h3 : (a : ℝ) = b := (sq_eq_sq₀ (by positivity) (by positivity)).mp h2
  exact_mod_cast h3

/-- Lagrange interpolation at the nodes `m k²`, evaluated at `1`. -/
theorem eval_one_eq (m : ℝ) (D : ℕ) (hm : 0 < m) (P : ℝ[X]) (hP : P.natDegree ≤ D) :
    P.eval 1 = ∑ j ∈ range (D + 1), P.eval (node m j) * lag m D j := by
  have hdeg : P.degree < #(range (D + 1)) := by
    rw [card_range]
    exact (degree_le_of_natDegree_le hP).trans_lt (by exact_mod_cast Nat.lt_succ_self D)
  have h := Lagrange.eq_interpolate (node_injOn m D hm) hdeg
  conv_lhs => rw [h]
  rw [Lagrange.interpolate_apply, eval_finsetSum]
  refine sum_congr rfl fun j _ => ?_
  rw [eval_mul, eval_C]
  congr 1
  unfold Lagrange.basis lag
  rw [eval_prod]
  refine prod_congr rfl fun k _ => ?_
  simp only [Lagrange.basisDivisor, eval_mul, eval_C, eval_sub, eval_X]
  rw [div_eq_inv_mul]

theorem range_erase_zero (D : ℕ) : (range (D + 1)).erase 0 = Icc 1 D := by
  ext k; simp only [mem_erase, mem_range, mem_Icc]; omega

theorem lag_zero_ge (m : ℝ) (D : ℕ) (hm : 1 ≤ m) :
    1 - ∑ k ∈ Icc 1 D, 1 / (m * (k : ℝ) ^ 2) ≤ lag m D 0 := by
  have hfac : ∀ k ∈ Icc 1 D, (1 - node m k) / (node m 0 - node m k) = 1 - 1 / (m * (k : ℝ) ^ 2) := by
    intro k hk
    have hk1 : (1 : ℝ) ≤ k := by exact_mod_cast (mem_Icc.mp hk).1
    have hpos : 0 < m * (k : ℝ) ^ 2 := by positivity
    simp only [node, Nat.cast_zero]
    field_simp
    ring
  unfold lag
  rw [range_erase_zero, prod_congr rfl hfac]
  refine one_sub_sum_le_prod _ _ (fun k hk => ?_) (fun k hk => ?_)
  · have hk1 : (1 : ℝ) ≤ k := by exact_mod_cast (mem_Icc.mp hk).1
    positivity
  · have hk1 : (1 : ℝ) ≤ k := by exact_mod_cast (mem_Icc.mp hk).1
    rw [div_le_one (by positivity)]
    nlinarith

theorem abs_lag_le (m : ℝ) (D j : ℕ) (hm : 1 ≤ m) (hj1 : 1 ≤ j) (hjD : j ≤ D) :
    |lag m D j| ≤ 2 / (m * (j : ℝ) ^ 2) := by
  have hj : (1 : ℝ) ≤ j := by exact_mod_cast hj1
  have hmj : 0 < m * (j : ℝ) ^ 2 := by positivity
  unfold lag
  rw [abs_prod]
  have h0mem : 0 ∈ (range (D + 1)).erase j :=
    mem_erase.mpr ⟨by omega, mem_range.mpr (Nat.succ_pos D)⟩
  rw [← mul_prod_erase _ _ h0mem]
  have hset : ((range (D + 1)).erase j).erase 0 = (Icc 1 D).erase j := by
    ext k; simp only [mem_erase, mem_range, mem_Icc]; omega
  rw [hset]
  have hfirst : |(1 - node m 0) / (node m j - node m 0)| = 1 / (m * (j : ℝ) ^ 2) := by
    simp only [node, Nat.cast_zero]
    rw [show (1 : ℝ) - m * 0 ^ 2 = 1 by ring, show m * (j : ℝ) ^ 2 - m * 0 ^ 2 = m * j ^ 2 by ring,
      abs_div, abs_one, abs_of_pos hmj]
  rw [hfirst]
  have hrest : ∏ k ∈ (Icc 1 D).erase j, |(1 - node m k) / (node m j - node m k)| ≤
      ∏ k ∈ (Icc 1 D).erase j, ((k : ℝ) ^ 2 / |(j : ℝ) ^ 2 - (k : ℝ) ^ 2|) := by
    refine prod_le_prod₀ (fun k _ => abs_nonneg _) (fun k hk => ?_)
    have hkj : k ≠ j := ne_of_mem_erase hk
    have hk1 : (1 : ℝ) ≤ k := by exact_mod_cast (mem_Icc.mp (mem_of_mem_erase hk)).1
    have hne : (j : ℝ) ^ 2 - (k : ℝ) ^ 2 ≠ 0 := by
      intro h
      have : (j : ℝ) = k := by
        have h' : (j : ℝ) ^ 2 = (k : ℝ) ^ 2 := by linarith
        exact (sq_eq_sq₀ (by positivity) (by positivity)).mp h'
      exact hkj (by exact_mod_cast this.symm)
    have ha : 0 < |(j : ℝ) ^ 2 - (k : ℝ) ^ 2| := abs_pos.mpr hne
    simp only [node]
    rw [show m * (j : ℝ) ^ 2 - m * (k : ℝ) ^ 2 = m * ((j : ℝ) ^ 2 - (k : ℝ) ^ 2) by ring,
      abs_div, abs_mul, abs_of_pos (by linarith : (0 : ℝ) < m)]
    have hnum : |1 - m * (k : ℝ) ^ 2| ≤ m * (k : ℝ) ^ 2 := by
      rw [abs_le]; constructor <;> nlinarith
    calc |1 - m * (k : ℝ) ^ 2| / (m * |(j : ℝ) ^ 2 - (k : ℝ) ^ 2|)
        ≤ (m * (k : ℝ) ^ 2) / (m * |(j : ℝ) ^ 2 - (k : ℝ) ^ 2|) := by gcongr
      _ = (k : ℝ) ^ 2 / |(j : ℝ) ^ 2 - (k : ℝ) ^ 2| := by
        rw [mul_div_mul_left _ _ (by linarith : m ≠ 0)]
  calc 1 / (m * (j : ℝ) ^ 2) *
        ∏ k ∈ (Icc 1 D).erase j, |(1 - node m k) / (node m j - node m k)|
      ≤ 1 / (m * (j : ℝ) ^ 2) * 2 := by
        gcongr
        exact hrest.trans (prod_ratio_le_two D j hj1 hjD)
    _ = 2 / (m * (j : ℝ) ^ 2) := by ring

end Interp

section Symm

variable {d : ℕ}

/-- Average of `G` over the weight-`k` slice of the cube `𝒫([d])`. -/
noncomputable def avg (G : Finset (Fin d) → ℝ) (k : ℕ) : ℝ :=
  (∑ U ∈ powersetCard k (univ : Finset (Fin d)), G U) / (d.choose k)

/-- `symPoly d t (x) = binom(x, t) / binom(d, t)` as a real polynomial of degree `t`. -/
noncomputable def symPoly (d t : ℕ) : ℝ[X] :=
  C (((t.factorial : ℝ) * d.choose t)⁻¹) * descPochhammer ℝ t

theorem symPoly_natDegree (d t : ℕ) : (symPoly d t).natDegree ≤ t :=
  (natDegree_C_mul_le _ _).trans (descPochhammer_natDegree ℝ t).le

theorem symPoly_eval (d t k : ℕ) (ht : t ≤ d) :
    (symPoly d t).eval (k : ℝ) = (k.choose t : ℝ) / d.choose t := by
  rw [symPoly, eval_mul, eval_C, descPochhammer_eval_eq_descFactorial,
    Nat.descFactorial_eq_factorial_mul_choose]
  have h1 : (0 : ℝ) < t.factorial := by exact_mod_cast Nat.factorial_pos t
  have h2 : (0 : ℝ) < d.choose t := by exact_mod_cast Nat.choose_pos ht
  push_cast
  field_simp

theorem card_supersets (T : Finset (Fin d)) (k : ℕ) :
    #((powersetCard k (univ : Finset (Fin d))).filter (fun U => T ⊆ U)) * d.choose #T =
      k.choose #T * d.choose k := by
  by_cases htk : #T ≤ k
  · have hc : #((powersetCard k (univ : Finset (Fin d))).filter (fun U => T ⊆ U)) =
        (d - #T).choose (k - #T) := by
      have hcard : #(univ \ T) = d - #T := by
        rw [card_sdiff_of_subset (subset_univ T), card_univ, Fintype.card_fin]
      rw [← hcard, ← card_powersetCard]
      refine card_nbij' (fun U => U \ T) (fun V => V ∪ T) ?_ ?_ ?_ ?_
      · intro U hU
        rw [mem_coe, mem_filter, mem_powersetCard] at hU
        rw [mem_coe, mem_powersetCard]
        exact ⟨sdiff_subset_sdiff (subset_univ _) (subset_refl _),
          by rw [card_sdiff_of_subset hU.2, hU.1.2]⟩
      · intro V hV
        rw [mem_coe, mem_powersetCard] at hV
        have hdisj : Disjoint V T := disjoint_of_subset_left hV.1 sdiff_disjoint
        rw [mem_coe, mem_filter, mem_powersetCard]
        refine ⟨⟨subset_univ _, ?_⟩, subset_union_right⟩
        rw [card_union_eq_card_add_card.mpr hdisj, hV.2]
        omega
      · intro U hU
        rw [mem_coe, mem_filter] at hU
        exact sdiff_union_of_subset hU.2
      · intro V hV
        rw [mem_coe, mem_powersetCard] at hV
        exact union_sdiff_cancel_right (disjoint_of_subset_left hV.1 sdiff_disjoint)
    rw [hc, mul_comm, ← Nat.choose_mul htk, mul_comm]
  · push Not at htk
    have h0 : (powersetCard k (univ : Finset (Fin d))).filter (fun U => T ⊆ U) = ∅ := by
      refine filter_eq_empty_iff.mpr fun U hU hTU => ?_
      have := card_le_card hTU
      rw [(mem_powersetCard.mp hU).2] at this
      omega
    rw [h0, Nat.choose_eq_zero_of_lt htk]
    simp

/-- **Minsky–Papert symmetrisation.** -/
theorem avg_eq (G : Finset (Fin d) → ℝ) (k : ℕ) (hk : k ≤ d) :
    avg G k = ∑ T : Finset (Fin d), mob G T * (symPoly d #T).eval (k : ℝ) := by
  unfold avg
  set P := powersetCard k (univ : Finset (Fin d)) with hP
  have hsum : ∑ U ∈ P, G U = ∑ T : Finset (Fin d), mob G T * #(P.filter (fun U => T ⊆ U)) := by
    calc ∑ U ∈ P, G U = ∑ U ∈ P, ∑ T ∈ U.powerset, mob G T :=
          sum_congr rfl fun U _ => (mob_inv U G).symm
      _ = ∑ U ∈ P, ∑ T : Finset (Fin d), if T ⊆ U then mob G T else 0 := by
          refine sum_congr rfl fun U _ => ?_
          rw [← sum_filter]
          congr 1
          ext T; simp
      _ = ∑ T : Finset (Fin d), ∑ U ∈ P, if T ⊆ U then mob G T else 0 := sum_comm
      _ = ∑ T : Finset (Fin d), mob G T * #(P.filter (fun U => T ⊆ U)) := by
          refine sum_congr rfl fun T _ => ?_
          rw [← sum_filter, sum_const, nsmul_eq_mul, mul_comm]
  rw [hsum, sum_div]
  refine sum_congr rfl fun T _ => ?_
  have hTd : #T ≤ d := (card_le_univ T).trans_eq (Fintype.card_fin d)
  rw [symPoly_eval d #T k hTd, mul_div_assoc]
  congr 1
  have hc := card_supersets T k
  have h1 : (0 : ℝ) < d.choose k := by exact_mod_cast Nat.choose_pos hk
  have h2 : (0 : ℝ) < d.choose #T := by exact_mod_cast Nat.choose_pos hTd
  rw [div_eq_div_iff h1.ne' h2.ne']
  exact_mod_cast hc

theorem avg_zero (G : Finset (Fin d) → ℝ) : avg G 0 = G ∅ := by
  simp [avg, powersetCard_zero]

theorem avg_one (G : Finset (Fin d) → ℝ) (hd : 1 ≤ d) (h1 : ∀ i, G {i} = -1) : avg G 1 = -1 := by
  unfold avg
  rw [powersetCard_one, sum_map]
  simp only [Function.Embedding.coeFn_mk, h1, sum_const, card_univ, Fintype.card_fin,
    Nat.choose_one_right, nsmul_eq_mul, mul_neg, mul_one]
  have : (d : ℝ) ≠ 0 := by exact_mod_cast (by omega : d ≠ 0)
  field_simp

theorem abs_avg_le (G : Finset (Fin d) → ℝ) (hG : ∀ U, |G U| ≤ 1) (k : ℕ) (hk : k ≤ d) :
    |avg G k| ≤ 1 := by
  unfold avg
  have h1 : (0 : ℝ) < d.choose k := by exact_mod_cast Nat.choose_pos hk
  rw [abs_div, abs_of_pos h1, div_le_one h1]
  calc |∑ U ∈ powersetCard k (univ : Finset (Fin d)), G U|
      ≤ ∑ U ∈ powersetCard k (univ : Finset (Fin d)), |G U| := abs_sum_le_sum_abs _ _
    _ ≤ ∑ U ∈ powersetCard k (univ : Finset (Fin d)), (1 : ℝ) := sum_le_sum fun U _ => hG U
    _ = d.choose k := by simp [card_powersetCard]

end Symm

/-- **Degree lower bound (Nisan–Szegedy type, constant 3).** Let `G : 𝒫([d]) → [-1,1]` with
`G ∅ = 1` and `G {i} = -1` for every `i`, and suppose every Möbius coefficient of `G` of order
`> D` vanishes (multilinear degree `≤ D`). Then `d ≤ 3 D²`. -/
theorem ns_bound {d D : ℕ} (G : Finset (Fin d) → ℝ) (hG : ∀ U, |G U| ≤ 1) (h0 : G ∅ = 1)
    (h1 : ∀ i, G {i} = -1) (hdeg : ∀ T : Finset (Fin d), D < #T → mob G T = 0) :
    d ≤ 3 * D ^ 2 := by
  by_contra hcon
  push Not at hcon
  have hd : 1 ≤ d := lt_of_le_of_lt (Nat.zero_le _) hcon
  rcases Nat.eq_zero_or_pos D with rfl | hD
  · -- degree 0: `G` would be constant
    have hi := hdeg {⟨0, hd⟩} (by simp)
    rw [← insert_empty, mob_insert _ (notMem_empty _), mob_empty, mob_empty, insert_empty, h0,
      h1] at hi
    norm_num at hi
  · set m := d / D ^ 2 with hm
    have hm3 : 3 ≤ m := (Nat.le_div_iff_mul_le (by positivity)).mpr hcon.le
    have hmD : m * D ^ 2 ≤ d := Nat.div_mul_le_self d (D ^ 2)
    have hmR : (3 : ℝ) ≤ m := by exact_mod_cast hm3
    have hm0 : (0 : ℝ) < m := by linarith
    have hjd : ∀ j ∈ range (D + 1), m * j ^ 2 ≤ d := fun j hj =>
      le_trans (Nat.mul_le_mul_left m (Nat.pow_le_pow_left (by
        have := mem_range.mp hj; omega) 2)) hmD
    have hnode : ∀ j : ℕ, node (m : ℝ) j = ((m * j ^ 2 : ℕ) : ℝ) := by
      intro j; simp [node]
    -- the interpolation identity for slice averages
    have hid : avg G 1 = ∑ j ∈ range (D + 1), avg G (m * j ^ 2) * lag m D j := by
      rw [avg_eq G 1 hd]
      calc ∑ T : Finset (Fin d), mob G T * (symPoly d #T).eval ((1 : ℕ) : ℝ)
          = ∑ T : Finset (Fin d), mob G T *
              ∑ j ∈ range (D + 1), (symPoly d #T).eval (node m j) * lag m D j := by
            refine sum_congr rfl fun T _ => ?_
            by_cases hT : D < #T
            · rw [hdeg T hT, zero_mul, zero_mul]
            · rw [Nat.cast_one,
                eval_one_eq (m : ℝ) D hm0 _ ((symPoly_natDegree d _).trans (not_lt.mp hT))]
        _ = ∑ j ∈ range (D + 1),
              (∑ T : Finset (Fin d), mob G T * (symPoly d #T).eval (node m j)) * lag m D j := by
            simp_rw [mul_sum, sum_mul]
            rw [sum_comm]
            refine sum_congr rfl fun j _ => sum_congr rfl fun T _ => by ring
        _ = ∑ j ∈ range (D + 1), avg G (m * j ^ 2) * lag m D j := by
            refine sum_congr rfl fun j hj => ?_
            rw [avg_eq G _ (hjd j hj), hnode j]
    rw [avg_one G hd h1, ← add_sum_erase _ _ (mem_range.mpr (Nat.succ_pos D)),
      show m * 0 ^ 2 = 0 by simp, avg_zero, h0, one_mul] at hid
    set rest := ∑ j ∈ (range (D + 1)).erase 0, avg G (m * j ^ 2) * lag m D j with hrestdef
    have hrest : |rest| ≤ ∑ j ∈ Icc 1 D, 2 / ((m : ℝ) * (j : ℝ) ^ 2) := by
      rw [hrestdef, ← range_erase_zero]
      refine (abs_sum_le_sum_abs _ _).trans (sum_le_sum fun j hj => ?_)
      have hj' : j ∈ Icc 1 D := by rwa [range_erase_zero] at hj
      have hj1 := (mem_Icc.mp hj').1
      have hjD := (mem_Icc.mp hj').2
      rw [abs_mul]
      have ha := abs_avg_le G hG (m * j ^ 2) (hjd j (mem_of_mem_erase hj))
      have hl := abs_lag_le (m : ℝ) D j (by linarith) hj1 hjD
      calc |avg G (m * j ^ 2)| * |lag m D j| ≤ 1 * |lag m D j| := by
            gcongr
        _ ≤ 2 / ((m : ℝ) * (j : ℝ) ^ 2) := by rw [one_mul]; exact hl
    have hl0 := lag_zero_ge (m : ℝ) D (by linarith)
    have hS := sum_inv_sq_le D hD
    set S := ∑ k ∈ Icc 1 D, (1 : ℝ) / (k : ℝ) ^ 2 with hSdef
    have e1 : ∑ k ∈ Icc 1 D, 1 / ((m : ℝ) * (k : ℝ) ^ 2) = S / m := by
      rw [hSdef, sum_div]
      refine sum_congr rfl fun k hk => ?_
      have hk1 : (1 : ℝ) ≤ k := by exact_mod_cast (mem_Icc.mp hk).1
      field_simp
    have e2 : ∑ k ∈ Icc 1 D, 2 / ((m : ℝ) * (k : ℝ) ^ 2) = 2 * (S / m) := by
      rw [← e1, mul_sum]
      refine sum_congr rfl fun k hk => ?_
      ring
    rw [e1] at hl0
    rw [e2] at hrest
    have hDpos : (0 : ℝ) < 1 / (D : ℝ) := by
      have : (0 : ℝ) < D := by exact_mod_cast hD
      positivity
    have hS2 : S < 2 := by linarith
    have hSm : S / m < 2 / 3 := by
      rw [div_lt_iff₀ hm0]; nlinarith
    have hrest' : rest = -1 - lag m D 0 := by linarith
    have hge : 1 + lag m D 0 ≤ |rest| := by
      rw [hrest']; exact le_abs.mpr (Or.inr (by linarith))
    linarith

end LatticeSensitivity
