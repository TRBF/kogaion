import Mathlib.Algebra.BigOperators.Intervals
import Mathlib.Algebra.Order.BigOperators.Ring.Finset
import Mathlib.Data.Nat.Factorial.Basic
import Mathlib.Basic.Real.Basic
import Mathlib.Order.Interval.Finset.Nat
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Push
import Mathlib.Tactic.Ring

/-!
# Elementary product estimates used for the discrete Markov-type inequality

The key estimate is `prod_ratio_le_two`: for `1 ≤ j ≤ D`,
`∏_{k ∈ [1,D], k ≠ j} k² / |j² - k²| = 2 (D!)² / ((D-j)! (D+j)!) ≤ 2`.
-/

namespace LatticeSensitivity

open Finset

theorem factorial_sq_le (D j : ℕ) (hj : j ≤ D) : (D.factorial) ^ 2 ≤ (D - j).factorial * (D + j).factorial := by
  have h1 := Nat.factorial_mul_descFactorial hj
  have h2 := Nat.factorial_mul_ascFactorial D j
  have h3 : D.descFactorial j ≤ (D + 1).ascFactorial j :=
    (Nat.descFactorial_le_pow D j).trans
      ((Nat.pow_le_pow_left (Nat.le_succ D) j).trans (Nat.pow_succ_le_ascFactorial (D + 1) j))
  calc D.factorial ^ 2 = D.factorial * ((D - j).factorial * D.descFactorial j) := by rw [h1]; ring
    _ ≤ D.factorial * ((D - j).factorial * (D + 1).ascFactorial j) := by gcongr
    _ = (D - j).factorial * (D + j).factorial := by rw [← h2]; ring

theorem prod_Icc_id (D : ℕ) : ∏ k ∈ Icc 1 D, (k : ℝ) = D.factorial := by
  induction D with
  | zero => simp
  | succ n ih =>
    rw [prod_Icc_succ_top (by omega), ih, Nat.factorial_succ]; push_cast; ring

theorem prod_Icc_add (j D : ℕ) : (∏ k ∈ Icc 1 D, ((j : ℝ) + k)) * j.factorial = (j + D).factorial := by
  induction D with
  | zero => simp
  | succ n ih =>
    rw [prod_Icc_succ_top (by omega), mul_right_comm, ih, show j + (n + 1) = (j + n) + 1 by ring,
      Nat.factorial_succ]
    push_cast; ring

theorem prod_Ioc_abs_sub (j n : ℕ) : ∏ k ∈ Ioc j (j + n), |(j : ℝ) - k| = n.factorial := by
  induction n with
  | zero => simp
  | succ n ih =>
    rw [show j + (n + 1) = (j + n) + 1 by ring, prod_Ioc_succ_top (by omega), ih,
      Nat.factorial_succ]
    push_cast
    rw [show (j : ℝ) - (j + n + 1) = -(n + 1) by ring, abs_neg, abs_of_pos (by positivity)]
    ring

theorem prod_Ico_abs_sub (n : ℕ) : ∏ k ∈ Ico 1 (n + 1), |((n + 1 : ℕ) : ℝ) - k| = n.factorial := by
  have h1 : ∏ k ∈ Ico 1 (n + 1), |((n + 1 : ℕ) : ℝ) - k| =
      ∏ k ∈ Ico 1 (n + 1), (((n + 1 - k : ℕ)) : ℝ) := by
    refine prod_congr rfl fun k hk => ?_
    have hk' : k ≤ n + 1 := (mem_Ico.mp hk).2.le
    rw [Nat.cast_sub hk', abs_of_nonneg (by have : (k : ℝ) ≤ (n + 1 : ℕ) := by exact_mod_cast hk'
                                            linarith)]
  rw [h1, prod_Ico_reflect (fun k : ℕ => (k : ℝ)) 1 (m := n + 1) (n := n + 1) (by omega)]
  have h2 := prod_Ico_id_eq_factorial n
  rw [show n + 1 + 1 - (n + 1) = 1 by omega, show n + 1 + 1 - 1 = n + 1 by omega]
  rw [← h2, Nat.cast_prod]

theorem erase_Icc_eq (D j : ℕ) (h1 : 1 ≤ j) (hj : j ≤ D) :
    (Icc 1 D).erase j = Ico 1 j ∪ Ioc j D := by
  ext k; simp only [mem_erase, mem_Icc, mem_union, mem_Ico, mem_Ioc]; omega

theorem prod_erase_abs_sub (D j : ℕ) (h1 : 1 ≤ j) (hj : j ≤ D) :
    ∏ k ∈ (Icc 1 D).erase j, |(j : ℝ) - k| = (j - 1).factorial * (D - j).factorial := by
  rw [erase_Icc_eq D j h1 hj, prod_union]
  · obtain ⟨n, rfl⟩ : ∃ n, j = n + 1 := ⟨j - 1, by omega⟩
    rw [prod_Ico_abs_sub n]
    obtain ⟨r, rfl⟩ : ∃ r, D = n + 1 + r := ⟨D - (n + 1), by omega⟩
    rw [prod_Ioc_abs_sub]
    simp
  · rw [disjoint_left]; intro k hk hk'; simp only [mem_Ico, mem_Ioc] at hk hk'; omega

/-- `∏_{k ∈ [1,D] \ {j}} k² / |j² - k²| ≤ 2` for `1 ≤ j ≤ D`. -/
theorem prod_ratio_le_two (D j : ℕ) (h1 : 1 ≤ j) (hj : j ≤ D) :
    ∏ k ∈ (Icc 1 D).erase j, ((k : ℝ) ^ 2 / |(j : ℝ) ^ 2 - (k : ℝ) ^ 2|) ≤ 2 := by
  have hjmem : j ∈ Icc 1 D := mem_Icc.mpr ⟨h1, hj⟩
  have hsplit : ∀ k ∈ (Icc 1 D).erase j, ((k : ℝ) ^ 2 / |(j : ℝ) ^ 2 - (k : ℝ) ^ 2|) =
      (k : ℝ) * k / (|(j : ℝ) - k| * ((j : ℝ) + k)) := by
    intro k hk
    have hk1 : 1 ≤ k := (mem_Icc.mp (mem_of_mem_erase hk)).1
    have hpos : (0 : ℝ) < j + k := by positivity
    rw [show (j : ℝ) ^ 2 - (k : ℝ) ^ 2 = ((j : ℝ) - k) * (j + k) by ring, abs_mul,
      abs_of_pos hpos]
    ring
  rw [prod_congr rfl hsplit, prod_div_distrib, prod_mul_distrib, prod_mul_distrib,
    prod_erase_abs_sub D j h1 hj]
  set A := ∏ k ∈ (Icc 1 D).erase j, (k : ℝ) with hA
  set Bp := ∏ k ∈ (Icc 1 D).erase j, ((j : ℝ) + k) with hBp
  have hA' : A * j = D.factorial := by
    rw [hA, mul_comm, mul_prod_erase _ (fun k : ℕ => (k : ℝ)) hjmem, prod_Icc_id]
  have hBp' : Bp * ((j : ℝ) + j) * j.factorial = (j + D).factorial := by
    rw [hBp, mul_comm Bp, mul_prod_erase _ (fun k : ℕ => ((j : ℝ) + k)) hjmem, prod_Icc_add]
  have hjf : (j.factorial : ℝ) = j * (j - 1).factorial := by
    obtain ⟨n, rfl⟩ : ∃ n, j = n + 1 := ⟨j - 1, by omega⟩
    simp [Nat.factorial_succ]
  have hfs : ((D.factorial : ℝ)) ^ 2 ≤ (D - j).factorial * (j + D).factorial := by
    rw [add_comm j D]; exact_mod_cast factorial_sq_le D j hj
  have hjpos : (0 : ℝ) < j := by exact_mod_cast h1
  have hf1 : (0 : ℝ) < (j - 1).factorial := by exact_mod_cast Nat.factorial_pos _
  have hf2 : (0 : ℝ) < (D - j).factorial := by exact_mod_cast Nat.factorial_pos _
  have hBpos : 0 < Bp := prod_pos fun k _ => by positivity
  rw [div_le_iff₀ (by positivity)]
  -- multiply by j² (2j) j! > 0
  have key : (A * A) * ((j : ℝ) * j * ((j + j) * j.factorial)) ≤
      2 * ((j - 1).factorial * (D - j).factorial * Bp) * ((j : ℝ) * j * ((j + j) * j.factorial)) := by
    have l : (A * A) * ((j : ℝ) * j * ((j + j) * j.factorial)) =
        (D.factorial : ℝ) ^ 2 * ((j + j) * j.factorial) := by rw [← hA']; ring
    have r : 2 * ((j - 1).factorial * (D - j).factorial * Bp) * ((j : ℝ) * j * ((j + j) * j.factorial))
        = ((j + j) * j.factorial) * ((D - j).factorial * (j + D).factorial) := by
      rw [← hBp', hjf]; ring
    rw [l, r, mul_comm]
    exact mul_le_mul_of_nonneg_left hfs (by positivity)
  exact le_of_mul_le_mul_right key (by positivity)

/-- Weierstrass product inequality `∏ (1 - a_k) ≥ 1 - ∑ a_k` for `a_k ∈ [0,1]`. -/
theorem one_sub_sum_le_prod {ι : Type*} [DecidableEq ι] (s : Finset ι) (a : ι → ℝ)
    (h0 : ∀ i ∈ s, 0 ≤ a i) (h1 : ∀ i ∈ s, a i ≤ 1) :
    1 - ∑ i ∈ s, a i ≤ ∏ i ∈ s, (1 - a i) := by
  induction s using Finset.induction_on with
  | empty => simp
  | @insert i s hi ih =>
    rw [sum_insert hi, prod_insert hi]
    have ih' := ih (fun k hk => h0 k (mem_insert_of_mem hk)) (fun k hk => h1 k (mem_insert_of_mem hk))
    have ha0 := h0 i (mem_insert_self i s)
    have ha1 := h1 i (mem_insert_self i s)
    have hs0 : 0 ≤ ∑ k ∈ s, a k := sum_nonneg fun k hk => h0 k (mem_insert_of_mem hk)
    nlinarith [mul_le_mul_of_nonneg_left ih' (sub_nonneg.mpr ha1), mul_nonneg ha0 hs0]

/-- `∑_{k=1}^D 1/k² ≤ 2 - 1/D` for `D ≥ 1`. -/
theorem sum_inv_sq_le (D : ℕ) (hD : 1 ≤ D) :
    ∑ k ∈ Icc 1 D, (1 : ℝ) / (k : ℝ) ^ 2 ≤ 2 - 1 / D := by
  induction D with
  | zero => omega
  | succ n ih =>
    rcases Nat.eq_zero_or_pos n with rfl | hn
    · norm_num
    rw [sum_Icc_succ_top (by omega)]
    have := ih hn
    have hn' : (0 : ℝ) < n := by exact_mod_cast hn
    have key : (1 : ℝ) / ((n + 1 : ℕ) : ℝ) ^ 2 ≤ 1 / n - 1 / ((n + 1 : ℕ) : ℝ) := by
      push_cast
      rw [div_sub_div _ _ hn'.ne' (by positivity), div_le_div_iff₀ (by positivity) (by positivity)]
      nlinarith
    linarith

end LatticeSensitivity
