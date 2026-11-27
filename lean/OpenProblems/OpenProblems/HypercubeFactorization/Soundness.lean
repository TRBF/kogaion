import OpenProblems.HypercubeFactorization.Checker
import Mathlib.Data.Nat.Bitwise

/-!
# Soundness of the checker

`BW D S y z v`: a walk in the base graph using only `S`-coloured edges.  We prove that
`checkGlobal` certifies the structural hypotheses `Glob D` and that `checkTriple D S`
certifies (1) connectivity of the base `S`-subgraph and (2) that each kernel generator
`e_f ⊕ a_f` is the label vector of a closed `S`-walk.
-/

namespace HypercubeFactorization

/-- Walks in the base graph `Cay(𝔽₂^m, {a_i})` (vertices encoded as naturals `< 2^m`, addition
is `xor`) using only edges whose base colour lies in `S`.  `BW D S y z v` means: there is a walk
from `y` to `z` whose label vector (sum of `e_i` over the labels `i` used, mod 2, encoded as a
natural number) is `v`. -/
inductive BW (D : Data) (S : List ℕ) : ℕ → ℕ → ℕ → Prop
  | refl (y : ℕ) : BW D S y y 0
  | step {y z v i : ℕ} : BW D S y z v → z < 2 ^ D.m → i < D.d → D.tau z i ∈ S →
      BW D S y (z ^^^ D.a i) (v ^^^ 2 ^ i)

/-- The global hypotheses certified by `checkGlobal`. -/
structure Glob (D : Data) : Prop where
  d_pos : 0 < D.d
  m_le : D.m ≤ D.d
  d_le : D.d ≤ 64
  a_low : ∀ i < D.m, D.a i = 2 ^ i
  a_lt : ∀ i < D.d, D.a i < 2 ^ D.m
  tau_lt : ∀ y < 2 ^ D.m, ∀ i < D.d, D.tau y i < D.d
  tau_cons : ∀ y < 2 ^ D.m, ∀ i < D.d, D.tau (y ^^^ D.a i) i = D.tau y i
  sig_inv : ∀ y < 2 ^ D.m, ∀ i < D.d, D.sig y (D.tau y i) = i

theorem allR_iff (p : ℕ → Bool) : ∀ (n lo : ℕ),
    allR p lo n = true ↔ ∀ k, lo ≤ k → k < lo + n → p k = true
  | 0, lo => by simp only [allR, true_iff]; intro k h1 h2; omega
  | n + 1, lo => by
    rw [allR, Bool.and_eq_true, allR_iff p n]
    constructor
    · rintro ⟨h1, h2⟩ k hk1 hk2
      rcases Nat.eq_or_lt_of_le hk1 with rfl | h
      · exact h1
      · exact h2 k h (by omega)
    · intro h
      exact ⟨h lo le_rfl (by omega), fun k hk1 hk2 => h k (by omega) (by omega)⟩

theorem glob_of_check {D : Data} (h : checkGlobal D = true) : Glob D := by
  simp only [checkGlobal, Bool.and_eq_true, Nat.blt_eq, Nat.ble_eq, Nat.beq_eq, allR_iff,
    Nat.zero_le, true_implies, Nat.zero_add] at h
  obtain ⟨⟨⟨⟨⟨h1, h2⟩, h3⟩, h4⟩, h5⟩, h6⟩ := h
  exact ⟨h1, h2, h3, h4, h5, fun y hy i hi => (h6 y hy i hi).1.1,
    fun y hy i hi => (h6 y hy i hi).1.2, fun y hy i hi => (h6 y hy i hi).2⟩

variable {D : Data} {S : List ℕ}

theorem BW.trans {y z w v u : ℕ} (h1 : BW D S y z v) (h2 : BW D S z w u) :
    BW D S y w (v ^^^ u) := by
  induction h2 with
  | refl => simpa using h1
  | step _ hz hi hs ih =>
    have := BW.step ih hz hi hs
    rwa [Nat.xor_assoc] at this

theorem BW.edge {z i : ℕ} (hz : z < 2 ^ D.m) (hi : i < D.d) (hs : D.tau z i ∈ S) :
    BW D S z (z ^^^ D.a i) (2 ^ i) := by
  simpa using BW.step (BW.refl (D := D) (S := S) z) hz hi hs

theorem BW.symm (hG : Glob D) {y z v : ℕ} (h : BW D S y z v) : BW D S z y v := by
  induction h with
  | refl => exact BW.refl _
  | @step z v i h hz hi hs ih =>
    have hz' : z ^^^ D.a i < 2 ^ D.m := Nat.xor_lt_two_pow hz (hG.a_lt _ hi)
    have e : BW D S (z ^^^ D.a i) z (2 ^ i) := by
      have := BW.edge (S := S) hz' hi (by rwa [hG.tau_cons z hz i hi])
      rwa [Nat.xor_assoc, Nat.xor_self, Nat.xor_zero] at this
    have := e.trans ih
    rwa [Nat.xor_comm (2 ^ i) v] at this

/-! ## Packed arrays and bits -/

theorem testBit_slot (P y j : ℕ) :
    (slot P y).testBit j = (decide (j < 64) && P.testBit (64 * y + j)) := by
  show ((P >>> (64 * y)) &&& (2 ^ 64 - 1)).testBit j = _
  rw [Nat.testBit_and, Nat.testBit_two_pow_sub_one, Nat.testBit_shiftRight, Bool.and_comm]

theorem slot_lt (P y : ℕ) : slot P y < 2 ^ 64 := by
  show ((P >>> (64 * y)) &&& (2 ^ 64 - 1)) < 2 ^ 64
  rw [Nat.and_two_pow_sub_one_eq_mod]; exact Nat.mod_lt _ (Nat.two_pow_pos _)

theorem slot_setSlot (P y w z : ℕ) (hw : w < 2 ^ 64) :
    slot (setSlot P y w) z = if z = y then w else slot P z := by
  apply Nat.eq_of_testBit_eq
  intro j
  rw [testBit_slot]
  by_cases hj : j < 64
  · show (decide (j < 64) && (P ^^^ ((slot P y ^^^ w) <<< (64 * y))).testBit (64 * z + j)) = _
    rw [Nat.testBit_xor, Nat.testBit_shiftLeft]
    by_cases hzy : z = y
    · subst hzy
      rw [if_pos rfl, show 64 * z + j - 64 * z = j by omega, Nat.testBit_xor, testBit_slot]
      have : (64 * z + j ≥ 64 * z) := by omega
      simp only [hj, this, decide_true, Bool.true_and]
      cases P.testBit (64 * z + j) <;> cases w.testBit j <;> rfl
    · rw [if_neg hzy, testBit_slot]
      have h2 : (decide (64 * z + j ≥ 64 * y) &&
          (slot P y ^^^ w).testBit (64 * z + j - 64 * y)) = false := by
        rcases Nat.lt_or_gt_of_ne hzy with h | h
        · have : ¬ (64 * z + j ≥ 64 * y) := by omega
          simp [this]
        · rw [Nat.testBit_lt_two_pow (lt_of_lt_of_le (Nat.xor_lt_two_pow (slot_lt P y) hw)
            (Nat.pow_le_pow_right (by decide) (by omega)))]
          simp
      rw [h2]; simp [hj]
  · have : (if z = y then w else slot P z).testBit j = false := by
      split
      · exact Nat.testBit_lt_two_pow (lt_of_lt_of_le hw
          (Nat.pow_le_pow_right (by decide) (by omega)))
      · rw [testBit_slot]; simp [hj]
    rw [this]; simp [hj]

theorem bit_eq (V z : ℕ) : bit V z = V.testBit z := by
  show Nat.beq ((V >>> z) &&& 1) 1 = V.testBit z
  rw [Nat.and_one_is_mod, Nat.shiftRight_eq_div_pow, Nat.testBit_eq_decide_div_mod_eq]
  rcases Nat.mod_two_eq_zero_or_one (V / 2 ^ z) with h | h <;> rw [h] <;> rfl

theorem testBit_or_two_pow (V z t : ℕ) :
    (V ||| 2 ^ z).testBit t = (V.testBit t || decide (t = z)) := by
  rw [Nat.testBit_or, Nat.testBit_two_pow]
  cases V.testBit t <;> simp [eq_comm]

/-! ## Linear algebra over the cycle labels -/

theorem BW.xor0 {u w : ℕ} (hu : BW D S 0 0 u) (hw : BW D S 0 0 w) : BW D S 0 0 (u ^^^ w) :=
  hu.trans hw

theorem reduce_iff {B : List ℕ} (hB : ∀ b ∈ B, BW D S 0 0 b) (v : ℕ) :
    BW D S 0 0 v ↔ BW D S 0 0 (reduce B v) := by
  induction B generalizing v with
  | nil => rfl
  | cons b B ih =>
    have hb := hB b (by simp)
    have ih' := ih (fun c hc => hB c (by simp [hc]))
    rw [reduce, ← ih']
    show _ ↔ BW D S 0 0 (cond (Nat.blt (v ^^^ b) v) (v ^^^ b) v)
    cases Nat.blt (v ^^^ b) v
    · rfl
    · simp only [Bool.cond_true]
      constructor
      · intro hv; exact hv.xor0 hb
      · intro hv; have := hv.xor0 hb; rwa [Nat.xor_assoc, Nat.xor_self, Nat.xor_zero] at this

theorem mem_ins {r b : ℕ} : ∀ {B : List ℕ}, b ∈ ins r B → b = r ∨ b ∈ B
  | [], h => by simpa [ins] using h
  | c :: B, h => by
    simp only [ins] at h
    cases hc : Nat.blt c r <;> rw [hc] at h
    · simp only [Bool.cond_false, List.mem_cons] at h
      rcases h with rfl | h
      · exact Or.inr (by simp)
      · rcases mem_ins h with h | h
        · exact Or.inl h
        · exact Or.inr (by simp [h])
    · simpa using h

/-! ## The DFS invariant -/

/-- Invariant of the DFS state. -/
def Inv (D : Data) (S : List ℕ) (σ : St) : Prop :=
  (∀ y, σ.V.testBit y = true → BW D S 0 y (slot σ.P y)) ∧ (∀ b ∈ σ.B, BW D S 0 0 b)

theorem stepColour_inv (hG : Glob D) {y v : ℕ} (hyv : BW D S 0 y v) (hv64 : v < 2 ^ 64)
    {s : ℕ} (hs : s ∈ S) (σ : St) (hσ : Inv D S σ) : Inv D S (stepColour D y v σ s) := by
  unfold stepColour
  simp only
  cases hc : (Nat.beq (D.tau y (D.sig y s)) s && Nat.blt (D.sig y s) D.d &&
      Nat.blt y (Nat.pow 2 D.m))
  · exact hσ
  simp only [Bool.and_eq_true, Nat.beq_eq, Nat.blt_eq] at hc
  obtain ⟨⟨h1, h2⟩, h3⟩ := hc
  have h3' : y < 2 ^ D.m := h3
  have hyz : BW D S 0 (y ^^^ D.a (D.sig y s)) (v ^^^ 2 ^ D.sig y s) :=
    BW.step hyv h3' h2 (by rw [h1]; exact hs)
  simp only [Bool.cond_true]
  cases hv : bit σ.V (Nat.xor y (D.a (D.sig y s)))
  · -- new vertex
    simp only [Bool.cond_false]
    refine ⟨?_, hσ.2⟩
    intro t ht
    have hw : v ^^^ 2 ^ D.sig y s < 2 ^ 64 :=
      Nat.xor_lt_two_pow hv64 (Nat.pow_lt_pow_right (by decide) (lt_of_lt_of_le h2 hG.d_le))
    show BW D S 0 t (slot (setSlot σ.P (y ^^^ D.a (D.sig y s)) (v ^^^ 2 ^ D.sig y s)) t)
    rw [slot_setSlot _ _ _ _ hw]
    change (σ.V ||| 2 ^ (y ^^^ D.a (D.sig y s))).testBit t = true at ht
    rw [testBit_or_two_pow] at ht
    split
    · subst_vars; exact hyz
    · rename_i htz
      simp [htz] at ht
      exact hσ.1 t ht
  · -- visited vertex: record a cycle label
    simp only [Bool.cond_true]
    rw [bit_eq] at hv
    have hzw := hσ.1 _ hv
    have hg : BW D S 0 0 (v ^^^ 2 ^ D.sig y s ^^^ slot σ.P (y ^^^ D.a (D.sig y s))) :=
      hyz.trans (hzw.symm hG)
    cases Nat.beq (Nat.xor (Nat.xor v (Nat.pow 2 (D.sig y s)))
        (slot σ.P (Nat.xor y (D.a (D.sig y s))))) 0 || Nat.beq σ.nB (Nat.sub D.d D.m)
    · simp only [Bool.cond_false]
      cases Nat.beq (reduce σ.B (Nat.xor (Nat.xor v (Nat.pow 2 (D.sig y s)))
        (slot σ.P (Nat.xor y (D.a (D.sig y s)))))) 0
      · simp only [Bool.cond_false]
        refine ⟨hσ.1, ?_⟩
        intro b hb
        rcases mem_ins hb with rfl | hb
        · exact (reduce_iff hσ.2 _).1 hg
        · exact hσ.2 b hb
      · exact hσ
    · exact hσ

theorem foldS_inv (hG : Glob D) {y v : ℕ} (hyv : BW D S 0 y v) (hv64 : v < 2 ^ 64) :
    ∀ (L : List ℕ), (∀ s ∈ L, s ∈ S) → ∀ σ, Inv D S σ → Inv D S (foldS D y v L σ)
  | [], _, σ, h => h
  | s :: L, hL, σ, h => foldS_inv hG hyv hv64 L (fun t ht => hL t (by simp [ht])) _
      (stepColour_inv hG hyv hv64 (hL s (by simp)) σ h)

theorem dfs_inv (hG : Glob D) : ∀ (fuel : ℕ) (σ : St), Inv D S σ → Inv D S (dfs D S fuel σ)
  | 0, σ, h => h
  | fuel + 1, σ, h => by
    unfold dfs
    split
    · exact h
    · rename_i y rest _
      cases hv : bit σ.V y
      · exact dfs_inv hG fuel _ ⟨h.1, h.2⟩
      · rw [bit_eq] at hv
        exact dfs_inv hG fuel _
          (foldS_inv hG (h.1 y hv) (slot_lt _ _) S (fun _ h => h) _ ⟨h.1, h.2⟩)

theorem init_inv : Inv D S initSt := by
  refine ⟨?_, by simp [initSt]⟩
  intro y hy
  simp only [initSt] at hy ⊢
  have : y = 0 := by
    by_contra h
    rw [show (1 : ℕ) = 2 ^ 0 from rfl, Nat.testBit_two_pow] at hy
    simp at hy; omega
  subst this
  exact BW.refl 0

/-- **Soundness of `checkTriple`.**  If it succeeds then (1) every base vertex is reachable from
`0` in the `S`-coloured base graph, and (2) for every `f ∈ [m, d)` the kernel vector
`e_f + a_f` is the label vector of a closed `S`-walk at `0`. -/
theorem checkTriple_sound (hG : Glob D) (h : checkTriple D S = true) :
    (∀ y < 2 ^ D.m, ∃ v, BW D S 0 y v) ∧
    (∀ f, D.m ≤ f → f < D.d → BW D S 0 0 (2 ^ f ^^^ D.a f)) := by
  simp only [checkTriple, Bool.and_eq_true, Nat.beq_eq, allR_iff] at h
  have hI := dfs_inv (S := S) hG (Nat.succ (Nat.pow 2 D.m)) initSt init_inv
  refine ⟨fun y hy => ⟨_, hI.1 y ?_⟩, fun f hf1 hf2 => ?_⟩
  · rw [h.1]
    show (2 ^ 2 ^ D.m - 1).testBit y = true
    rw [Nat.testBit_two_pow_sub_one]; simpa using hy
  · have := h.2 f hf1 (by show f < D.m + (D.d - D.m); omega)
    rw [reduce_iff hI.2]
    show BW D S 0 0 (reduce _ (Nat.xor (Nat.pow 2 f) (D.a f)))
    rw [this]
    exact BW.refl 0

end HypercubeFactorization
