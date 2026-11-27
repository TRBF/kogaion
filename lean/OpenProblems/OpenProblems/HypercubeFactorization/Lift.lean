import OpenProblems.HypercubeFactorization.Statement
import OpenProblems.HypercubeFactorization.Soundness
import Mathlib.Data.ZMod.Basic
import Mathlib.Data.Nat.Bits
import Mathlib.Algebra.BigOperators.Pi
import Mathlib.Algebra.Module.LinearMap.Defs
import Mathlib.Algebra.Module.Pi
import Mathlib.Algebra.BigOperators.GroupWithZero.Action
import Mathlib.Data.Finset.Sort

/-!
# The Covering Lemma (sufficient direction) and the lifted 1-factorization

Given base data `D` (label vectors `a_i ∈ 𝔽₂^m`, a proper `d`-edge-colouring `τ` of the
Cayley graph `Γ = Cay(𝔽₂^m, {a_i})`), the linear map `L : 𝔽₂^d → 𝔽₂^m`, `e_i ↦ a_i`,
lifts `τ` to the colouring `c(x, i) = τ(L x, i)` of `Q_d`.

* `lifted_isOneFactorization`: the lift is a 1-factorization of `Q_d`.
* `reach_all` (Covering Lemma, direction "⇐" of Lemma 4(iii)): if for a colour set `S` the
  base `S`-subgraph is connected (every base vertex is reached from `0`) and the label
  vectors of closed `S`-walks generate `ker L` (here: each kernel generator `e_f + a_f`,
  `m ≤ f < d`, is such a label vector), then the `S`-union of the lift is connected.
-/

namespace HypercubeFactorization

open Finset

/-! ## Bit vectors -/

/-- The bits `0..k-1` of `n` as a vector in `𝔽₂^k`. -/
def toVec (k n : ℕ) : Fin k → ZMod 2 := fun i => if n.testBit i then 1 else 0

/-- Inverse of `toVec` on `[0, 2^k)`. -/
def fromVec : (k : ℕ) → (Fin k → ZMod 2) → ℕ
  | 0, _ => 0
  | k + 1, u => Nat.bit (decide (u 0 = 1)) (fromVec k (Fin.tail u))

theorem testBit_fromVec : ∀ (k : ℕ) (u : Fin k → ZMod 2) (j : ℕ),
    (fromVec k u).testBit j = if h : j < k then decide (u ⟨j, h⟩ = 1) else false
  | 0, u, j => by simp [fromVec]
  | k + 1, u, 0 => by simp [fromVec]; rfl
  | k + 1, u, j + 1 => by
      rw [fromVec, Nat.testBit_bit_succ, testBit_fromVec k]
      by_cases h : j < k
      · simp [h, Fin.tail]; rfl
      · simp [h]

theorem z2_cases : ∀ a : ZMod 2, a = 0 ∨ a = 1 := by decide

theorem z2_add_self : ∀ a : ZMod 2, a + a = 0 := by decide

theorem z2_xor : ∀ a b : ZMod 2, decide (a + b = 1) = (decide (a = 1) ^^ decide (b = 1)) := by
  decide

theorem vec_add_self {k : ℕ} (u : Fin k → ZMod 2) : u + u = 0 := by
  funext i; exact z2_add_self _

theorem fromVec_add (k : ℕ) (u w : Fin k → ZMod 2) :
    fromVec k (u + w) = fromVec k u ^^^ fromVec k w := by
  apply Nat.eq_of_testBit_eq
  intro j
  rw [Nat.testBit_xor, testBit_fromVec, testBit_fromVec, testBit_fromVec]
  split
  · simp only [Pi.add_apply]; exact z2_xor _ _
  · rfl

theorem fromVec_toVec {k n : ℕ} (h : n < 2 ^ k) : fromVec k (toVec k n) = n := by
  apply Nat.eq_of_testBit_eq
  intro j
  rw [testBit_fromVec]
  split
  · simp only [toVec]; split <;> simp_all
  · rw [Nat.testBit_lt_two_pow (lt_of_lt_of_le h (Nat.pow_le_pow_right (by norm_num) (by omega)))]

theorem fromVec_lt (k : ℕ) (u : Fin k → ZMod 2) : fromVec k u < 2 ^ k := by
  apply Nat.lt_pow_two_of_testBit
  intro i hi
  rw [testBit_fromVec, dif_neg (by omega)]

theorem fromVec_zero (k : ℕ) : fromVec k 0 = 0 := by
  apply Nat.eq_of_testBit_eq
  intro j
  rw [testBit_fromVec]
  split <;> simp

theorem fromVec_inj {k : ℕ} {u w : Fin k → ZMod 2} (h : fromVec k u = fromVec k w) : u = w := by
  funext i
  have := congrArg (fun n => n.testBit i) h
  simp only [testBit_fromVec, i.isLt, dif_pos] at this
  rcases z2_cases (u i) with h1 | h1 <;> rcases z2_cases (w i) with h2 | h2 <;>
    simp_all

theorem toVec_xor (k a b : ℕ) : toVec k (a ^^^ b) = toVec k a + toVec k b := by
  funext i
  simp only [toVec, Nat.testBit_xor, Pi.add_apply]
  cases a.testBit i <;> cases b.testBit i <;> decide

theorem toVec_zero (k : ℕ) : toVec k 0 = 0 := by
  funext i; simp [toVec]

theorem toVec_two_pow {k i : ℕ} (h : i < k) : toVec k (2 ^ i) = e ⟨i, h⟩ := by
  funext j
  simp only [toVec, Nat.testBit_two_pow, e, Pi.single_apply, Fin.ext_iff]
  by_cases hij : i = j.val
  · simp [hij]
  · simp [hij, Ne.symm hij]

/-! ## The linear map `L` and the lifted colouring -/

variable (D : Data)

/-- `L : 𝔽₂^d → 𝔽₂^m`, `e_i ↦ a_i`. -/
def Lmap : (Fin D.d → ZMod 2) →ₗ[ZMod 2] (Fin D.m → ZMod 2) where
  toFun x := ∑ i, x i • toVec D.m (D.a i)
  map_add' x y := by simp [add_smul, Finset.sum_add_distrib]
  map_smul' c x := by simp [Finset.smul_sum, mul_smul]

theorem Lmap_e (i : Fin D.d) : Lmap D (e i) = toVec D.m (D.a i) := by
  simp [Lmap, e, Pi.single_apply]

/-- Base vertex (as a natural number `< 2^m`) under the vertex `x` of `Q_d`. -/
def enc (x : Cube D.d) : ℕ := fromVec D.m (Lmap D x)

variable {D}

theorem enc_lt (x : Cube D.d) : enc D x < 2 ^ D.m := fromVec_lt _ _

theorem enc_zero : enc D 0 = 0 := by simp [enc, fromVec_zero]

theorem enc_add_e (hG : Glob D) (x : Cube D.d) (i : Fin D.d) :
    enc D (x + e i) = enc D x ^^^ D.a i := by
  simp only [enc, map_add, Lmap_e, fromVec_add, fromVec_toVec (hG.a_lt i i.isLt)]

/-! ## Lifting base walks -/

variable {S : List ℕ}

/-- **Path lifting.** A base walk from `enc x` with label vector `v` lifts to a walk in any
graph `H` on `Q_d` that contains the lifted `S`-coloured edges; it ends at `x + v`. -/
theorem lift (hG : Glob D) (H : SimpleGraph (Cube D.d))
    (hH : ∀ x (i : Fin D.d), D.tau (enc D x) i ∈ S → H.Adj x (x + e i))
    {y z v : ℕ} (h : BW D S y z v) :
    ∀ x, enc D x = y → H.Reachable x (x + toVec D.d v) ∧ enc D (x + toVec D.d v) = z := by
  induction h with
  | refl => intro x hx; simp [toVec_zero, hx]
  | @step z v i h hz hi hs ih =>
    intro x hx
    obtain ⟨hr, he⟩ := ih x hx
    have hv : x + toVec D.d (v ^^^ 2 ^ i) = (x + toVec D.d v) + e ⟨i, hi⟩ := by
      rw [toVec_xor, toVec_two_pow hi, add_assoc]
    rw [hv]
    refine ⟨hr.trans (SimpleGraph.Adj.reachable (hH _ _ ?_)), ?_⟩
    · rw [he]; exact hs
    · rw [enc_add_e hG, he]

theorem lift_closed (hG : Glob D) (H : SimpleGraph (Cube D.d))
    (hH : ∀ x (i : Fin D.d), D.tau (enc D x) i ∈ S → H.Adj x (x + e i))
    (hT : ∀ y < 2 ^ D.m, ∃ v, BW D S 0 y v) {g : ℕ} (hg : BW D S 0 0 g) (x : Cube D.d) :
    H.Reachable x (x + toVec D.d g) := by
  obtain ⟨p, hp⟩ := hT (enc D x) (enc_lt x)
  have h1 := ((hp.symm hG).trans hg).trans hp
  rw [Nat.xor_comm p g, Nat.xor_assoc, Nat.xor_self, Nat.xor_zero] at h1
  exact (lift hG H hH h1 x rfl).1

/-! ## The kernel of `L` -/

theorem Lmap_apply_of_low (hG : Glob D) (w : Cube D.d) (hw : ∀ j : Fin D.d, D.m ≤ j.val → w j = 0)
    (j : Fin D.m) : Lmap D w j = w ⟨j.val, lt_of_lt_of_le j.isLt hG.m_le⟩ := by
  have key : ∀ i : Fin D.d, w i * toVec D.m (D.a i) j =
      if i = ⟨j.val, lt_of_lt_of_le j.isLt hG.m_le⟩ then w i else 0 := by
    intro i
    by_cases hi : D.m ≤ i.val
    · rw [hw i hi, zero_mul]; split <;> simp
    · push Not at hi
      rw [hG.a_low i hi, toVec_two_pow hi, e, Pi.single_apply]
      by_cases h : i.val = j.val
      · rw [if_pos (Fin.ext h.symm), if_pos (Fin.ext h), mul_one]
      · rw [if_neg (fun h' => h (congrArg Fin.val h').symm),
          if_neg (fun h' => h (congrArg Fin.val h')), mul_zero]
  simp only [Lmap, LinearMap.coe_mk, AddHom.coe_mk, Finset.sum_apply, Pi.smul_apply, smul_eq_mul]
  rw [Finset.sum_congr rfl (fun i _ => key i), Finset.sum_ite_eq']
  simp

theorem toVec_low (hG : Glob D) {f : ℕ} (hf : f < D.d) :
    ∀ j : Fin D.d, D.m ≤ j.val → toVec D.d (D.a f) j = 0 := by
  intro j hj
  simp only [toVec]
  rw [Nat.testBit_lt_two_pow (lt_of_lt_of_le (hG.a_lt f hf)
    (Nat.pow_le_pow_right (by norm_num) hj))]
  simp

theorem Lmap_toVec_a (hG : Glob D) {f : ℕ} (hf : f < D.d) :
    Lmap D (toVec D.d (D.a f)) = toVec D.m (D.a f) := by
  funext j
  rw [Lmap_apply_of_low hG _ (toVec_low hG hf)]
  rfl

/-- The kernel generator `κ_f = e_f + a_f`. -/
def kappa (D : Data) (f : Fin D.d) : Cube D.d := toVec D.d (2 ^ f.val ^^^ D.a f)

theorem Lmap_kappa (hG : Glob D) (f : Fin D.d) : Lmap D (kappa D f) = 0 := by
  rw [kappa, toVec_xor, toVec_two_pow f.isLt, map_add, Lmap_toVec_a hG f.isLt]
  have : (⟨f.val, f.isLt⟩ : Fin D.d) = f := rfl
  rw [this, Lmap_e, vec_add_self]

theorem kappa_high (hG : Glob D) (f j : Fin D.d) (hj : D.m ≤ j.val) :
    kappa D f j = if f = j then 1 else 0 := by
  have := toVec_low hG f.isLt j hj
  simp only [kappa, toVec_xor, Pi.add_apply, this, add_zero, toVec_two_pow f.isLt]
  simp [e, Pi.single_apply, eq_comm]

/-- Every vector of `ker L` is a combination of the `κ_f` with `f ≥ m`. -/
theorem ker_span (hG : Glob D) (u : Cube D.d) (hu : Lmap D u = 0) :
    u = ∑ f ∈ univ.filter (fun f : Fin D.d => D.m ≤ f.val), u f • kappa D f := by
  set X := ∑ f ∈ univ.filter (fun f : Fin D.d => D.m ≤ f.val), u f • kappa D f
  set w := u + X with hw
  have hX : Lmap D X = 0 := by
    simp only [X, map_sum, map_smul, Lmap_kappa hG, smul_zero, Finset.sum_const_zero]
  have hLw : Lmap D w = 0 := by rw [hw, map_add, hu, hX, add_zero]
  have hhigh : ∀ j : Fin D.d, D.m ≤ j.val → w j = 0 := by
    intro j hj
    have : X j = u j := by
      simp only [X, Finset.sum_apply, Pi.smul_apply, smul_eq_mul]
      rw [Finset.sum_congr rfl (fun f _ => by rw [kappa_high hG f j hj])]
      simp [hj]
    rw [hw, Pi.add_apply, this, z2_add_self]
  have hw0 : w = 0 := by
    funext j
    by_cases hj : D.m ≤ j.val
    · exact hhigh j hj
    · push Not at hj
      have := Lmap_apply_of_low hG w hhigh ⟨j.val, hj⟩
      rw [hLw] at this
      simpa using this.symm
  calc u = u + (X + X) := by rw [vec_add_self, add_zero]
    _ = w + X := by rw [hw, add_assoc]
    _ = X := by rw [hw0, zero_add]

/-! ## The Covering Lemma (sufficient direction) -/

/-- **Covering Lemma, "⇐" direction (certificate form).**  Let `H` be any graph on `Q_d`
containing every edge `{x, x + e_i}` whose lifted colour `τ(L x, i)` lies in `S`.  Suppose
(1) every base vertex is reachable from `0` by an `S`-walk, and (2) for every `f ∈ [m, d)`
the kernel generator `e_f + a_f` is the label vector of a closed `S`-walk at `0`.
Then `H` is connected. -/
theorem reach_all (hG : Glob D) (H : SimpleGraph (Cube D.d))
    (hH : ∀ x (i : Fin D.d), D.tau (enc D x) i ∈ S → H.Adj x (x + e i))
    (hT : ∀ y < 2 ^ D.m, ∃ v, BW D S 0 y v)
    (hK : ∀ f, D.m ≤ f → f < D.d → BW D S 0 0 (2 ^ f ^^^ D.a f)) :
    H.Connected := by
  -- `good u`: translation by `u` stays in the same component, everywhere.
  let good : Cube D.d → Prop := fun u => ∀ x, H.Reachable x (x + u)
  have good_add : ∀ u w, good u → good w → good (u + w) := by
    intro u w hu hw x
    have := (hu x).trans (hw (x + u))
    rwa [add_assoc] at this
  have good_zero : good 0 := fun x => by simp
  have good_kappa : ∀ f : Fin D.d, D.m ≤ f.val → good (kappa D f) := fun f hf x =>
    lift_closed hG H hH hT (hK f hf f.isLt) x
  have good_ker : ∀ u, Lmap D u = 0 → good u := by
    intro u hu
    rw [ker_span hG u hu]
    apply Finset.sum_induction _ good good_add good_zero
    intro f hf
    simp only [Finset.mem_filter, Finset.mem_univ, true_and] at hf
    rcases z2_cases (u f) with h | h
    · rw [h, zero_smul]; exact good_zero
    · rw [h, one_smul]; exact good_kappa f hf
  rw [SimpleGraph.connected_iff_exists_forall_reachable]
  refine ⟨0, fun x => ?_⟩
  obtain ⟨p, hp⟩ := hT (enc D x) (enc_lt x)
  obtain ⟨h1, h2⟩ := lift hG H hH hp 0 enc_zero
  rw [zero_add] at h1 h2
  have hL : Lmap D (toVec D.d p) = Lmap D x := fromVec_inj h2
  have hk : Lmap D (toVec D.d p + x) = 0 := by rw [map_add, hL, vec_add_self]
  have := good_ker _ hk (toVec D.d p)
  rw [← add_assoc, vec_add_self, zero_add] at this
  exact h1.trans this

/-- **Covering Lemma, "⇐" direction (span form).**  If the base `S`-subgraph is connected
(every base vertex is reached from `0`) and every vector of `ker L` is the label vector of a
closed `S`-walk at `0` (the closed-walk labels form a group, so this is "the cycle labels span
`ker L`"), then every graph `H` on `Q_d` containing the lifted `S`-coloured edges is connected. -/
theorem reach_all_span (hG : Glob D) (H : SimpleGraph (Cube D.d))
    (hH : ∀ x (i : Fin D.d), D.tau (enc D x) i ∈ S → H.Adj x (x + e i))
    (hT : ∀ y < 2 ^ D.m, ∃ v, BW D S 0 y v)
    (hK : ∀ u : Cube D.d, Lmap D u = 0 → ∃ g, BW D S 0 0 g ∧ toVec D.d g = u) :
    H.Connected := by
  rw [SimpleGraph.connected_iff_exists_forall_reachable]
  refine ⟨0, fun x => ?_⟩
  obtain ⟨p, hp⟩ := hT (enc D x) (enc_lt x)
  obtain ⟨h1, h2⟩ := lift hG H hH hp 0 enc_zero
  rw [zero_add] at h1 h2
  have hL : Lmap D (toVec D.d p) = Lmap D x := fromVec_inj h2
  have hk : Lmap D (toVec D.d p + x) = 0 := by rw [map_add, hL, vec_add_self]
  obtain ⟨g, hg, hgu⟩ := hK _ hk
  have := lift_closed hG H hH hT hg (toVec D.d p)
  rw [hgu, ← add_assoc, vec_add_self, zero_add] at this
  exact h1.trans this

end HypercubeFactorization
