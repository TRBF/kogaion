import OpenProblems.LatticeSensitivity.HuangArchive

/-!
# Huang's theorem for full-degree Boolean functions (Gotsman–Linial step)

From `Sensitivity.huang_degree_theorem` (copied verbatim from Mathlib's `Archive/Sensitivity.lean`)
we derive: if `g : {0,1}^m → Bool` has nonzero top Fourier/Möbius coefficient, i.e.
`∑_p (-1)^{|p|} (-1)^{g p} ≠ 0`, then some vertex `p` has at least `√m` sensitive coordinates,
stated without square roots as `m ≤ s_p(g)^2`.
-/

namespace LatticeSensitivity

open Finset Sensitivity

/-- Flip coordinate `i` of a hypercube vertex. -/
def flip {m : ℕ} (p : Q m) (i : Fin m) : Q m := Function.update p i (!p i)

/-- The parity character `χ(p) = (-1)^{#{i | p i}}`. -/
def chi {m : ℕ} (p : Q m) : ℤ := ∏ i, (if p i then -1 else 1)

/-- `±1` encoding of a colour: `false ↦ 1` (red), `true ↦ -1` (blue). -/
def sgn (b : Bool) : ℤ := if b then -1 else 1

theorem chi_eq {m : ℕ} (p : Q m) : chi p = 1 ∨ chi p = -1 := by
  unfold chi
  refine Finset.prod_induction _ (fun x : ℤ => x = 1 ∨ x = -1) ?_ (Or.inl rfl) ?_
  · rintro a b (rfl | rfl) (rfl | rfl) <;> simp
  · intro i _; by_cases h : p i <;> simp [h]

theorem sgn_eq (b : Bool) : sgn b = 1 ∨ sgn b = -1 := by cases b <;> simp [sgn]

theorem chi_flip {m : ℕ} (p : Q m) (i : Fin m) : chi (flip p i) = - chi p := by
  unfold chi
  rw [← Finset.mul_prod_erase _ _ (mem_univ i), ← Finset.mul_prod_erase _ _ (mem_univ i)]
  have : ∏ j ∈ univ.erase i, (if flip p i j then (-1 : ℤ) else 1) =
      ∏ j ∈ univ.erase i, (if p j then -1 else 1) :=
    prod_congr rfl fun j hj => by
      simp [flip, Function.update_of_ne (ne_of_mem_erase hj)]
  rw [this]
  simp only [flip, Function.update_self]
  cases p i <;> simp

theorem eq_flip_of_adjacent {m : ℕ} {q y : Q m} (h : y ∈ q.adjacent) :
    ∃ i, y = flip q i := by
  obtain ⟨i, hi, huniq⟩ := h
  refine ⟨i, funext fun j => ?_⟩
  by_cases hj : j = i
  · subst hj
    simp only [flip, Function.update_self]
    cases hq : q j <;> cases hy : y j <;> simp_all
  · simp only [flip, Function.update_of_ne hj]
    by_contra hne
    exact hj (huniq j (Ne.symm hne))

/-- **Huang's theorem, full-degree form** (`s(g) ≥ √(deg g)` when `deg g = m`). -/
theorem huang_full_degree {m : ℕ} (g : Q m → Bool)
    (h : ∑ p : Q m, chi p * sgn (g p) ≠ 0) :
    ∃ p : Q m, m ≤ (univ.filter (fun i => g (flip p i) ≠ g p)).card ^ 2 := by
  classical
  cases m with
  | zero => exact ⟨fun _ => true, Nat.zero_le _⟩
  | succ n =>
  set σ : Q (n + 1) → ℤ := fun p => chi p * sgn (g p) with hσ
  have hσv : ∀ p, σ p = 1 ∨ σ p = -1 := by
    intro p
    rcases chi_eq p with h1 | h1 <;> rcases sgn_eq (g p) with h2 | h2 <;> simp [hσ, h1, h2]
  set Hp := univ.filter (fun p => σ p = 1) with hHp
  set Hn := univ.filter (fun p => ¬ σ p = 1) with hHn
  have hcard : Hp.card + Hn.card = 2 ^ (n + 1) := by
    rw [hHp, hHn, card_filter_add_card_filter_not, card_univ, Q.card]
  have hsum : ∑ p : Q (n + 1), σ p = (Hp.card : ℤ) - Hn.card := by
    rw [← sum_filter_add_sum_filter_not univ (fun p => σ p = 1)]
    rw [sum_congr rfl (fun p hp => (mem_filter.mp hp).2),
      sum_congr rfl (fun p hp => ((hσv p).resolve_left (mem_filter.mp hp).2))]
    simp [hHp, hHn, sub_eq_add_neg]
  have hne : Hp.card ≠ Hn.card := by
    intro he; apply h; rw [show (∑ p : Q (n+1), chi p * sgn (g p)) = ∑ p, σ p from rfl, hsum, he,
      sub_self]
  -- one of the two classes has at least `2^n + 1` elements, and `σ` is constant on it
  obtain ⟨H, hHcard, hHconst⟩ : ∃ H : Finset (Q (n + 1)), 2 ^ n + 1 ≤ H.card ∧
      ∀ p ∈ H, ∀ q ∈ H, σ p = σ q := by
    have h2 : 2 ^ (n + 1) = 2 ^ n + 2 ^ n := by ring
    rcases lt_or_gt_of_ne hne with hlt | hlt
    · refine ⟨Hn, by omega, fun p hp q hq => ?_⟩
      rw [(hσv p).resolve_left (mem_filter.mp hp).2, (hσv q).resolve_left (mem_filter.mp hq).2]
    · refine ⟨Hp, by omega, fun p hp q hq => ?_⟩
      rw [(mem_filter.mp hp).2, (mem_filter.mp hq).2]
  obtain ⟨q, hqH, hq⟩ := huang_degree_theorem (↑H : Set (Q (n + 1)))
    (by simp only [Finset.toFinset_coe, ge_iff_le]; exact hHcard)
  refine ⟨q, ?_⟩
  set B := univ.filter (fun i => g (flip q i) ≠ g q) with hB
  have hsub : Set.toFinset ((↑H : Set (Q (n + 1))) ∩ q.adjacent) ⊆ B.image (flip q) := by
    intro y hy
    rw [Set.mem_toFinset] at hy
    obtain ⟨hyH, hyadj⟩ := hy
    obtain ⟨i, rfl⟩ := eq_flip_of_adjacent hyadj
    refine mem_image.mpr ⟨i, mem_filter.mpr ⟨mem_univ _, ?_⟩, rfl⟩
    intro hgi
    have e1 := hHconst _ hyH q hqH
    simp only [hσ, chi_flip, hgi] at e1
    have : chi q * sgn (g q) = 0 := by linarith
    rcases chi_eq q with h1 | h1 <;> rcases sgn_eq (g q) with h2 | h2 <;> simp [h1, h2] at this
  have hle : #(Set.toFinset ((↑H : Set (Q (n + 1))) ∩ q.adjacent)) ≤ B.card :=
    (card_le_card hsub).trans card_image_le
  have hreal : Real.sqrt ((n : ℝ) + 1) ≤ (B.card : ℝ) := by
    refine hq.trans ?_
    norm_cast
    convert hle
  have := (Real.sqrt_le_left (by positivity)).mp hreal
  exact_mod_cast this

end LatticeSensitivity
