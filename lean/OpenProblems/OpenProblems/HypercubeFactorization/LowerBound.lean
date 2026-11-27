import OpenProblems.HypercubeFactorization.Construction
import Mathlib.GroupTheory.Perm.Cycle.Basic
import Mathlib.GroupTheory.Perm.Sign
import Mathlib.Data.Fintype.Pi
import Mathlib.Algebra.BigOperators.Pi

/-!
# Lower bound `r(d) ≥ 3` for `d ≥ 3` (Laufer; Behague, Theorem 1)

If every union of two distinct 1-factors of `Q_d` were connected, then every pair of factors
would form a Hamilton cycle.  Writing `P_i` for the partner map of factor `i` and `τ_{ji}` for
the permutation `P_j ∘ P_i` of the even vertices, a Hamiltonian pair gives a single cycle of
length `2^{d-1}` (even), so `sign τ_{ji} = -1`; but `τ_{ik} τ_{kj} τ_{ji} = 1`, a contradiction
(three factors exist since `d ≥ 3`).  `GoodR d 1` would imply `GoodR d 2`.
-/

namespace HypercubeFactorization

open Finset Equiv

variable {d : ℕ}

/-- Parity of a vertex of `Q_d`. -/
def par (x : Cube d) : ZMod 2 := ∑ i, x i

theorem par_add_e (x : Cube d) (i : Fin d) : par (x + e i) = par x + 1 := by
  simp [par, Finset.sum_add_distrib, e]

theorem par_adj {x y : Cube d} (h : (Q d).Adj x y) : par y = par x + 1 := by
  obtain ⟨i, rfl⟩ := Q_adj_iff.1 h
  exact par_add_e x i

theorem par_zero : par (0 : Cube d) = 0 := by simp [par]

theorem z2_ne_zero {a : ZMod 2} (h : a ≠ 0) : a = 1 := by
  rcases z2_cases a with h' | h'
  · exact absurd h' h
  · exact h'

theorem reach_induct {V : Type} {G : SimpleGraph V} (P : V → Prop)
    (hP : ∀ u w, G.Adj u w → P u → P w) {a b : V} (h : G.Reachable a b) (ha : P a) : P b := by
  obtain ⟨p⟩ := h
  induction p with
  | nil => exact ha
  | cons hadj _ ih => exact ih (hP _ _ hadj ha)

section Factorization

variable {ι : Type} {M : ι → (Q d).Subgraph} (hM : IsOneFactorization (Q d) M)
include hM

/-- The partner of `x` in the perfect matching `M i`. -/
noncomputable def partner (i : ι) (x : Cube d) : Cube d :=
  ((SimpleGraph.Subgraph.isPerfectMatching_iff.1 (hM.1 i)) x).exists.choose

theorem adj_partner (i : ι) (x : Cube d) : (M i).Adj x (partner hM i x) :=
  ((SimpleGraph.Subgraph.isPerfectMatching_iff.1 (hM.1 i)) x).exists.choose_spec

theorem eq_partner {i : ι} {x y : Cube d} (h : (M i).Adj x y) : y = partner hM i x :=
  ((SimpleGraph.Subgraph.isPerfectMatching_iff.1 (hM.1 i)) x).unique h (adj_partner hM i x)

theorem partner_partner (i : ι) (x : Cube d) : partner hM i (partner hM i x) = x :=
  (eq_partner hM (adj_partner hM i x).symm).symm

theorem par_partner (i : ι) (x : Cube d) : par (partner hM i x) = par x + 1 :=
  par_adj ((M i).adj_sub (adj_partner hM i x))

theorem par_partner2 (i j : ι) (x : Cube d) : par (partner hM j (partner hM i x)) = par x := by
  rw [par_partner, par_partner, add_assoc, z2_add_self, add_zero]

/-- `τ_{ji}`: `P_j ∘ P_i` on even vertices, identity on odd vertices. -/
noncomputable def tau2 (i j : ι) : Perm (Cube d) where
  toFun x := if par x = 0 then partner hM j (partner hM i x) else x
  invFun x := if par x = 0 then partner hM i (partner hM j x) else x
  left_inv x := by
    by_cases hx : par x = 0
    · simp only [hx, if_true, par_partner2, partner_partner]
    · simp only [hx, if_false]
  right_inv x := by
    by_cases hx : par x = 0
    · simp only [hx, if_true, par_partner2, partner_partner]
    · simp only [hx, if_false]

theorem tau2_apply_even {i j : ι} {x : Cube d} (hx : par x = 0) :
    tau2 hM i j x = partner hM j (partner hM i x) := if_pos hx

theorem tau2_apply_odd {i j : ι} {x : Cube d} (hx : par x ≠ 0) : tau2 hM i j x = x := if_neg hx

theorem tau2_triangle (i j k : ι) : tau2 hM k i * (tau2 hM j k * tau2 hM i j) = 1 := by
  refine Equiv.Perm.ext (fun x => ?_)
  simp only [Perm.mul_apply, Perm.one_apply]
  by_cases hx : par x = 0
  · have h1 : tau2 hM i j x = partner hM j (partner hM i x) := tau2_apply_even hM hx
    have h2 : tau2 hM j k (partner hM j (partner hM i x)) = partner hM k (partner hM i x) := by
      rw [tau2_apply_even hM (by rw [par_partner2]; exact hx), partner_partner]
    have h3 : tau2 hM k i (partner hM k (partner hM i x)) = x := by
      rw [tau2_apply_even hM (by rw [par_partner2]; exact hx), partner_partner, partner_partner]
    rw [h1, h2, h3]
  · rw [tau2_apply_odd hM hx, tau2_apply_odd hM hx, tau2_apply_odd hM hx]

theorem tau2_ne {i j : ι} (hij : i ≠ j) {x : Cube d} (hx : par x = 0) : tau2 hM i j x ≠ x := by
  rw [tau2_apply_even hM hx]
  intro h
  have h1 : partner hM i x = partner hM j x := by
    have := congrArg (partner hM j) h
    rwa [partner_partner] at this
  have hQ : (Q d).Adj x (partner hM i x) := (M i).adj_sub (adj_partner hM i x)
  have hu := (hM.2 x _ hQ).unique (adj_partner hM i x)
    (by rw [h1]; exact adj_partner hM j x)
  exact hij hu

/-- If `M i ∪ M j` is connected then `τ_{ji}` is a single cycle through all even vertices. -/
theorem tau2_isCycle {i j : ι} (hij : i ≠ j) [DecidableEq ι]
    (hc : (⨆ k ∈ ({i, j} : Finset ι), M k).spanningCoe.Connected) :
    (tau2 hM i j).IsCycle ∧ ∀ x, tau2 hM i j x ≠ x ↔ par x = 0 := by
  have hsupp : ∀ x, tau2 hM i j x ≠ x ↔ par x = 0 := by
    intro x
    constructor
    · intro h; by_contra hx; exact h (tau2_apply_odd hM hx)
    · exact tau2_ne hM hij
  refine ⟨⟨0, (hsupp 0).2 par_zero, ?_⟩, hsupp⟩
  -- invariant transported along the connected union
  let τ := tau2 hM i j
  let A : Cube d → Prop := fun v =>
    if par v = 0 then τ.SameCycle 0 v else τ.SameCycle 0 (partner hM i v)
  have hA : ∀ u w, (⨆ k ∈ ({i, j} : Finset ι), M k).spanningCoe.Adj u w → A u → A w := by
    intro u w huw hu
    rw [SimpleGraph.Subgraph.spanningCoe_adj] at huw
    simp only [SimpleGraph.Subgraph.iSup_adj, Finset.mem_insert, Finset.mem_singleton] at huw
    obtain ⟨k, hk, hkuw⟩ := huw
    have hw := eq_partner hM hkuw
    subst hw
    by_cases hpu : par u = 0
    · have hpw : par (partner hM k u) ≠ 0 := by
        rw [par_partner, hpu]; decide
      simp only [A, hpu, if_true] at hu
      simp only [A, hpw, if_false]
      rcases hk with rfl | rfl
      · rw [partner_partner]; exact hu
      · -- `P_i P_j u = τ⁻¹ u`
        have : τ (partner hM i (partner hM k u)) = u := by
          rw [tau2_apply_even hM (by rw [par_partner2]; exact hpu), partner_partner,
            partner_partner]
        rw [← Perm.sameCycle_apply_right, this]; exact hu
    · have hpw : par (partner hM k u) = 0 := by
        rw [par_partner, z2_ne_zero hpu]; decide
      simp only [A, hpu, if_false] at hu
      simp only [A, hpw, if_true]
      rcases hk with rfl | rfl
      · exact hu
      · have hp : par (partner hM i u) = 0 := by rw [par_partner, z2_ne_zero hpu]; decide
        have : τ (partner hM i u) = partner hM k u := by
          rw [tau2_apply_even hM hp, partner_partner]
        rw [← this, Perm.sameCycle_apply_right]; exact hu
  intro y hy
  have hy0 := (hsupp y).1 hy
  have := reach_induct A hA (hc.preconnected 0 y) (by simp only [A, par_zero, if_true]; rfl)
  simpa only [A, hy0, if_true] using this

end Factorization

/-- The number of even vertices of `Q_d` is even for `d ≥ 2`. -/
theorem card_even_even (hd : 2 ≤ d) :
    Even (univ.filter (fun x : Cube d => par x = 0)).card := by
  have h0 : (⟨0, by omega⟩ : Fin d) = ⟨0, by omega⟩ := rfl
  let i0 : Fin d := ⟨0, by omega⟩
  have hbij : (univ.filter (fun x : Cube d => par x = 0)).card =
      (univ.filter (fun x : Cube d => ¬ par x = 0)).card := by
    apply Finset.card_nbij' (· + e i0) (· + e i0)
    · intro x hx
      simp only [Finset.coe_filter, Finset.mem_univ, true_and, Set.mem_setOf_eq] at hx ⊢
      rw [par_add_e, hx]; decide
    · intro x hx
      simp only [Finset.coe_filter, Finset.mem_univ, true_and, Set.mem_setOf_eq] at hx ⊢
      rw [par_add_e, z2_ne_zero hx]; decide
    · intro x _; simp only [add_e_add_e]
    · intro x _; simp only [add_e_add_e]
  have htot := Finset.card_filter_add_card_filter_not (s := (univ : Finset (Cube d)))
    (fun x : Cube d => par x = 0)
  rw [Finset.card_univ, Fintype.card_fun, ZMod.card, Fintype.card_fin, ← hbij] at htot
  obtain ⟨k, rfl⟩ : ∃ k, d = k + 2 := ⟨d - 2, by omega⟩
  refine ⟨2 ^ k, ?_⟩
  rw [pow_succ, pow_succ] at htot
  omega

theorem not_goodR_two (hd : 3 ≤ d) : ¬ GoodR d 2 := by
  classical
  rintro ⟨ι, M, hM, hconn⟩
  -- three distinct factors: those containing the edges `{0, e 0}`, `{0, e 1}`, `{0, e 2}`
  let f : Fin d → ι := fun l => (hM.2 0 (0 + e l) (Q_adj_add_e 0 l)).exists.choose
  have hf : ∀ l, (M (f l)).Adj 0 (0 + e l) := fun l =>
    (hM.2 0 (0 + e l) (Q_adj_add_e 0 l)).exists.choose_spec
  have hfinj : ∀ l l', f l = f l' → l = l' := by
    intro l l' h
    have h1 := eq_partner hM (hf l)
    have h2 := eq_partner hM (hf l')
    rw [h] at h1
    exact e_inj (add_left_cancel (h1.trans h2.symm))
  let i := f ⟨0, by omega⟩
  let j := f ⟨1, by omega⟩
  let k := f ⟨2, by omega⟩
  have hij : i ≠ j := fun h => by have := hfinj _ _ h; simp [Fin.ext_iff] at this
  have hjk : j ≠ k := fun h => by have := hfinj _ _ h; simp [Fin.ext_iff] at this
  have hki : k ≠ i := fun h => by have := hfinj _ _ h; simp [Fin.ext_iff] at this
  have hsign : ∀ a b : ι, a ≠ b → Perm.sign (tau2 hM a b) = -1 := by
    intro a b hab
    obtain ⟨hcyc, hsupp⟩ := tau2_isCycle hM hab (hconn {a, b} (Finset.card_pair hab))
    rw [hcyc.sign]
    have : (tau2 hM a b).support = univ.filter (fun x : Cube d => par x = 0) := by
      ext x; simp [Perm.mem_support, hsupp]
    rw [this, (card_even_even (by omega)).neg_one_pow]
  have h := congrArg Perm.sign (tau2_triangle hM i j k)
  rw [Perm.sign_mul, Perm.sign_mul, hsign _ _ hki.symm.symm, hsign _ _ hjk, hsign _ _ hij,
    Perm.sign_one] at h
  · exact absurd h (by decide)

theorem not_goodR_one (hd : 3 ≤ d) : ¬ GoodR d 1 := by
  classical
  rintro ⟨ι, M, hM, hconn⟩
  apply not_goodR_two hd
  refine ⟨ι, M, hM, fun T hT => ?_⟩
  obtain ⟨a, ha⟩ : T.Nonempty := Finset.card_pos.1 (by omega)
  apply (hconn {a} (Finset.card_singleton a)).mono
  intro u w huw
  rw [SimpleGraph.Subgraph.spanningCoe_adj] at huw ⊢
  simp only [SimpleGraph.Subgraph.iSup_adj, Finset.mem_singleton] at huw ⊢
  obtain ⟨k, rfl, h⟩ := huw
  exact ⟨k, ha, h⟩

end HypercubeFactorization

namespace HypercubeFactorization

/-- For `d ≥ 3`, a witness for `GoodR d 3` pins down `r(d) = 3`. -/
theorem r_eq_three_of_goodR {d : ℕ} (hd : 3 ≤ d) (h : GoodR d 3) : r d = 3 :=
  r_eq_three_of h (not_goodR_one hd) (not_goodR_two hd)

end HypercubeFactorization
