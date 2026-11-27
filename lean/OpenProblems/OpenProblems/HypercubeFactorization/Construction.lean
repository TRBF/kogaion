import OpenProblems.HypercubeFactorization.Lift

/-!
# From a checked base certificate to `GoodR d 3`

The lift `c(x, i) = τ(L x, i)` of a checked base colouring is turned into a family of perfect
matchings `factor hG k` (`k : Fin d`) of `Q_d`, which is a 1-factorization, and every union of
three distinct factors is connected (Covering Lemma + `checkTriple_sound`).
-/

namespace HypercubeFactorization

open Finset

variable {D : Data}

/-- The lifted colour of the edge `{x, x + e i}` of `Q_d`. -/
def liftCol (hG : Glob D) (x : Cube D.d) (i : Fin D.d) : Fin D.d :=
  ⟨D.tau (enc D x) i % D.d, Nat.mod_lt _ hG.d_pos⟩

theorem liftCol_val (hG : Glob D) (x : Cube D.d) (i : Fin D.d) :
    (liftCol hG x i).val = D.tau (enc D x) i :=
  Nat.mod_eq_of_lt (hG.tau_lt _ (enc_lt x) _ i.isLt)

theorem liftCol_add_e (hG : Glob D) (x : Cube D.d) (i : Fin D.d) :
    liftCol hG (x + e i) i = liftCol hG x i := by
  apply Fin.ext
  rw [liftCol_val, liftCol_val, enc_add_e hG, hG.tau_cons _ (enc_lt x) _ i.isLt]

theorem liftCol_inj (hG : Glob D) (x : Cube D.d) : Function.Injective (liftCol hG x) := by
  intro i j h
  have h' := congrArg Fin.val h
  rw [liftCol_val, liftCol_val] at h'
  apply Fin.ext
  rw [← hG.sig_inv _ (enc_lt x) _ i.isLt, ← hG.sig_inv _ (enc_lt x) _ j.isLt, h']

theorem e_ne_zero {d : ℕ} (i : Fin d) : e i ≠ 0 := by
  intro h
  have := congrFun h i
  simp [e] at this

theorem e_inj {d : ℕ} {i j : Fin d} (h : e i = e j) : i = j := by
  by_contra hij
  have := congrFun h i
  simp [e, hij] at this

theorem add_e_ne {d : ℕ} (x : Cube d) (i : Fin d) : x ≠ x + e i := by
  intro h
  apply e_ne_zero i
  have := congrArg (· - x) h
  simpa using this.symm

theorem add_e_add_e {d : ℕ} (x : Cube d) (i : Fin d) : x + e i + e i = x := by
  rw [add_assoc, vec_add_self, add_zero]

theorem Q_adj_add_e {d : ℕ} (x : Cube d) (i : Fin d) : (Q d).Adj x (x + e i) := by
  rw [Q, SimpleGraph.fromRel_adj]
  exact ⟨add_e_ne x i, Or.inl ⟨i, rfl⟩⟩

theorem Q_adj_iff {d : ℕ} {x y : Cube d} : (Q d).Adj x y ↔ ∃ i, y = x + e i := by
  constructor
  · intro h
    rw [Q, SimpleGraph.fromRel_adj] at h
    rcases h.2 with ⟨i, hi⟩ | ⟨i, hi⟩
    · exact ⟨i, hi⟩
    · exact ⟨i, by rw [hi, add_e_add_e]⟩
  · rintro ⟨i, rfl⟩; exact Q_adj_add_e x i

/-- The `k`-th 1-factor of the lifted factorization. -/
def factor (hG : Glob D) (k : Fin D.d) : (Q D.d).Subgraph where
  verts := Set.univ
  Adj x y := ∃ i, y = x + e i ∧ liftCol hG x i = k
  adj_sub := by rintro x y ⟨i, rfl, -⟩; exact Q_adj_add_e x i
  edge_vert := fun _ => Set.mem_univ _
  symm := ⟨by
    rintro x y ⟨i, rfl, hk⟩
    exact ⟨i, (add_e_add_e x i).symm, by rw [liftCol_add_e]; exact hk⟩⟩

theorem factor_isPerfectMatching (hG : Glob D) (k : Fin D.d) :
    (factor hG k).IsPerfectMatching := by
  rw [SimpleGraph.Subgraph.isPerfectMatching_iff]
  intro x
  obtain ⟨i, hi⟩ := (Finite.injective_iff_surjective.1 (liftCol_inj hG x)) k
  refine ⟨x + e i, ⟨i, rfl, hi⟩, ?_⟩
  rintro y ⟨j, rfl, hj⟩
  rw [liftCol_inj hG x (hi.trans hj.symm)]

theorem factor_isOneFactorization (hG : Glob D) :
    IsOneFactorization (Q D.d) (factor hG) := by
  refine ⟨factor_isPerfectMatching hG, ?_⟩
  intro x y hxy
  obtain ⟨i, rfl⟩ := Q_adj_iff.1 hxy
  refine ⟨liftCol hG x i, ⟨i, rfl, rfl⟩, ?_⟩
  rintro k ⟨j, hj, rfl⟩
  have := e_inj (add_left_cancel hj)
  rw [this]

/-- Three distinct naturals can be listed increasingly. -/
theorem sort3 {a b c : ℕ} (hab : a ≠ b) (hac : a ≠ c) (hbc : b ≠ c) :
    ∃ p q r, p < q ∧ q < r ∧ ∀ t, (t = a ∨ t = b ∨ t = c) ↔ (t = p ∨ t = q ∨ t = r) := by
  rcases lt_or_gt_of_ne hab with h1 | h1 <;> rcases lt_or_gt_of_ne hac with h2 | h2 <;>
    rcases lt_or_gt_of_ne hbc with h3 | h3
  · exact ⟨a, b, c, h1, h3, fun t => Iff.rfl⟩
  · exact ⟨a, c, b, h2, h3, fun t => by omega⟩
  · omega
  · exact ⟨c, a, b, h2, h1, fun t => by omega⟩
  · exact ⟨b, a, c, h1, h2, fun t => by omega⟩
  · omega
  · exact ⟨b, c, a, h3, h2, fun t => by omega⟩
  · exact ⟨c, b, a, h3, h1, fun t => by omega⟩

/-- **Main reduction.** If the global check passes and `checkTriple` passes for every triple
`p < q < r < d`, then the lifted factorization witnesses `GoodR d 3`. -/
theorem goodR_of_checks (hG : Glob D)
    (hT : ∀ p q r, p < q → q < r → r < D.d → checkTriple D [p, q, r] = true) :
    GoodR D.d 3 := by
  refine ⟨Fin D.d, factor hG, factor_isOneFactorization hG, ?_⟩
  intro T hT3
  obtain ⟨x, y, z, hxy, hxz, hyz, rfl⟩ := Finset.card_eq_three.1 hT3
  obtain ⟨p, q, r, hpq, hqr, hmem⟩ := sort3 (Fin.val_ne_of_ne hxy) (Fin.val_ne_of_ne hxz)
    (Fin.val_ne_of_ne hyz)
  have hr : r < D.d := by
    have := (hmem r).2 (by simp)
    rcases this with h | h | h <;> rw [h] <;> exact Fin.isLt _
  obtain ⟨h1, h2⟩ := checkTriple_sound hG (hT p q r hpq hqr hr)
  apply reach_all hG _ ?_ h1 h2
  intro w i hs
  rw [SimpleGraph.Subgraph.spanningCoe_adj]
  simp only [SimpleGraph.Subgraph.iSup_adj]
  refine ⟨liftCol hG w i, ?_⟩
  have hc : liftCol hG w i ∈ ({x, y, z} : Finset (Fin D.d)) := by
    have hv := (hmem (liftCol hG w i).val).2 (by
      rw [liftCol_val]; simpa using hs)
    simp only [Finset.mem_insert, Finset.mem_singleton]
    rcases hv with h | h | h
    · exact Or.inl (Fin.ext h)
    · exact Or.inr (Or.inl (Fin.ext h))
    · exact Or.inr (Or.inr (Fin.ext h))
  exact ⟨hc, i, rfl, rfl⟩

end HypercubeFactorization

namespace HypercubeFactorization

theorem allR_append {p : ℕ → Bool} {lo n1 n2 : ℕ} (h1 : allR p lo n1 = true)
    (h2 : allR p (lo + n1) n2 = true) : allR p lo (n1 + n2) = true := by
  rw [allR_iff] at *
  intro k hk1 hk2
  by_cases hk : k < lo + n1
  · exact h1 k hk1 hk
  · exact h2 k (by omega) (by omega)

theorem checkRange_append {D : Data} {lo n1 n2 : ℕ} (h1 : checkRange D lo n1 = true)
    (h2 : checkRange D (lo + n1) n2 = true) : checkRange D lo (n1 + n2) = true :=
  allR_append h1 h2

theorem checkRange_zero (D : Data) : checkRange D 0 0 = true := rfl

theorem checkRange_one {D : Data} {s3 : ℕ} (h : checkTop D s3 = true) :
    checkRange D s3 1 = true := by
  simp [checkRange, allR, h]

/-- `checkGlobal` + `checkRange D 0 d` (all triples) gives `GoodR d 3`. -/
theorem goodR_of_checkRange {D : Data} (hG : checkGlobal D = true)
    (hC : checkRange D 0 D.d = true) : GoodR D.d 3 := by
  apply goodR_of_checks (glob_of_check hG)
  intro p q r hpq hqr hr
  rw [checkRange, allR_iff] at hC
  have h := hC r (Nat.zero_le _) (by omega)
  rw [checkTop, allR_iff] at h
  have h' := h q (Nat.zero_le _) (by omega)
  rw [checkPair, allR_iff] at h'
  exact h' p (Nat.zero_le _) (by omega)

end HypercubeFactorization
