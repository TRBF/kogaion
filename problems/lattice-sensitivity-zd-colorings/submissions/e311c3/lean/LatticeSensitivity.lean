import OpenProblems.LatticeSensitivity.Mobius
import OpenProblems.LatticeSensitivity.NisanSzegedy
import OpenProblems.LatticeSensitivity.HuangCorollary
import Mathlib.Data.Set.Card
import Mathlib.Data.Finset.Sort
import Mathlib.Order.Interval.Finset.Defs
import Mathlib.Data.Int.Interval
import Mathlib.Analysis.SpecialFunctions.Pow.Real

/-!
# A polynomial lower bound for the sensitivity of nontrivial 2-colourings of `ℤ^d`

Informal statement (S. Aaronson, MathOverflow Q31482):
Let `C` be a red/blue colouring of `ℤ^d` such that the origin is red and every coordinate axis
through the origin contains a blue point. Two lattice points are *neighbours* if their Euclidean
distance is `1`. `s_x(C)` is the number of neighbours of `x` coloured differently from `x`, and
`s(C) = max_x s_x(C)`. Question: lower-bound `s(C)` in terms of `d`.

Proved here (sorry-free): `s(C) ≥ (d/3)^{1/4}`, i.e. some `x` has `d ≤ 3 · s_x(C)^4`
(`lattice_sensitivity_lower_bound`, `lattice_sensitivity_lower_bound_rpow`), and more precisely
`s(C) ≥ √|S|` for every coordinate set `S` carrying a nonzero top coefficient of the corner
function (`sens_ge_sqrt_of_corner_coeff`).

The informal proof (attempt 01) gives `(d/2)^{1/4}` via the Nisan–Szegedy bound
`deg ≥ √(d/2)`; we prove the slightly weaker `deg ≥ √(d/3)` (`ns_bound`) since the
Ehlich–Zeller/Markov inequality is not in Mathlib.

## Mapping informal → Lean
* `ℤ^d`                                  ↦ `Pt d := Fin d → ℤ`
* "neighbours (Euclidean distance 1)"     ↦ `LatticeAdj x y := ∑ i, (x i - y i)^2 = 1`
* colouring, red / blue                   ↦ `C : Pt d → Bool`, `false` = red, `true` = blue
* "origin red, each axis has a blue point" ↦ `NontrivialColoring C :=
     C 0 = false ∧ ∀ i, ∃ b : ℤ, b ≠ 0 ∧ C (Pi.single i b) = true`
  (`Pi.single i b = b • e_i`; `b ≠ 0` is automatic from `C 0 = false` but kept for fidelity)
* `s_x(C)`                                ↦ `sens C x := {y | LatticeAdj x y ∧ C y ≠ C x}.ncard`
  (this set is finite, see `finite_neighbours`, so `ncard` is its cardinality)
* `s(C) ≥ k`                              ↦ `∃ x, k ≤ sens C x` (the max over `x` of naturals)
-/

namespace LatticeSensitivity

open Finset Sensitivity

/-! ## Definitions and statement -/

/-- Points of the lattice `ℤ^d`. -/
abbrev Pt (d : ℕ) := Fin d → ℤ

/-- Lattice neighbours: Euclidean distance exactly `1`. -/
def LatticeAdj {d : ℕ} (x y : Pt d) : Prop := ∑ i, (x i - y i) ^ 2 = 1

/-- Aaronson's nontriviality: the origin is red (`false`) and on each coordinate axis there is a
blue (`true`) point `b • e_i`, `b ≠ 0`. -/
def NontrivialColoring {d : ℕ} (C : Pt d → Bool) : Prop :=
  C 0 = false ∧ ∀ i : Fin d, ∃ b : ℤ, b ≠ 0 ∧ C (Pi.single i b) = true

/-- The sensitivity `s_x(C)`: number of lattice neighbours of `x` coloured differently. -/
noncomputable def sens {d : ℕ} (C : Pt d → Bool) (x : Pt d) : ℕ :=
  {y : Pt d | LatticeAdj x y ∧ C y ≠ C x}.ncard

/-! ## Auxiliary lemmas -/

theorem finite_neighbours {d : ℕ} (x : Pt d) : {y : Pt d | LatticeAdj x y}.Finite := by
  refine (Set.Finite.pi (t := fun i => Set.Icc (x i - 1) (x i + 1))
    (fun i => Set.finite_Icc _ _)).subset ?_
  intro y hy
  simp only [Set.mem_ofPred_eq, LatticeAdj] at hy
  simp only [Set.mem_pi, Set.mem_univ, Set.mem_Icc, true_implies]
  intro i
  have h := Finset.single_le_sum (f := fun j => (x j - y j) ^ 2) (fun j _ => sq_nonneg _)
    (mem_univ i)
  rw [hy] at h
  constructor <;> nlinarith

theorem mob_cast {α : Type*} (G : Finset α → ℤ) (T : Finset α) :
    mob (fun U => (G U : ℝ)) T = ((mob G T : ℤ) : ℝ) := by
  unfold mob; push_cast; rfl

theorem neg_one_pow_sub {m n : ℕ} (h : n ≤ m) :
    ((-1 : ℤ) ^ (m - n)) = (-1) ^ m * (-1) ^ n := by
  obtain ⟨r, rfl⟩ := Nat.exists_eq_add_of_le h
  rw [Nat.add_sub_cancel_left, pow_add]
  have : ((-1 : ℤ) ^ n) * (-1) ^ n = 1 := by rw [← pow_add, ← two_mul, pow_mul]; simp
  calc (-1 : ℤ) ^ r = ((-1) ^ n * (-1) ^ n) * (-1) ^ r := by rw [this, one_mul]
    _ = _ := by ring

theorem chi_eq_pow {m : ℕ} (p : Q m) : chi p = (-1) ^ #(univ.filter fun k => p k = true) := by
  unfold chi
  rw [prod_ite]
  simp

/-- **Unit-cube step (Steps 3–5 + Huang).** If the unit mixed difference of the `±1` encoding of
`C` over the coordinate set `S` is nonzero at `x`, then some lattice point has sensitivity at
least `√|S|`. -/
theorem unit_cube_sens {d : ℕ} (C : Pt d → Bool) (S : Finset (Fin d)) (x : Pt d)
    (h : mdiff (fun y => sgn (C y)) 1 S x ≠ 0) :
    ∃ y : Pt d, #S ≤ sens C y ^ 2 := by
  classical
  set m := #S with hm
  set e : Fin m ↪o Fin d := S.orderEmbOfFin rfl with he
  set φ : Q m → Finset (Fin d) := fun p => (univ.filter fun k => p k = true).map e.toEmbedding
    with hφ
  have mem_φ : ∀ (p : Q m) (k : Fin m), e k ∈ φ p ↔ p k = true := by
    intro p k
    simp only [hφ, mem_map, mem_filter, mem_univ, true_and, RelEmbedding.coe_toEmbedding]
    constructor
    · rintro ⟨k', hk', hkk⟩; rw [← e.injective hkk]; exact hk'
    · intro hk; exact ⟨k, hk, rfl⟩
  have mem_φ' : ∀ (p : Q m) (j : Fin d), j ∈ φ p → ∃ k, e k = j := by
    intro p j hj
    simp only [hφ, mem_map, mem_filter, mem_univ, true_and, RelEmbedding.coe_toEmbedding] at hj
    obtain ⟨k, _, hk⟩ := hj; exact ⟨k, hk⟩
  have φ_sub : ∀ p, φ p ⊆ S := by
    intro p j hj
    obtain ⟨k, rfl⟩ := mem_φ' p j hj
    exact S.orderEmbOfFin_mem rfl k
  set P : Q m → Pt d := fun p => x + vec 1 (φ p) with hP
  set g : Q m → Bool := fun p => C (P p) with hg
  -- the mixed difference equals `± ∑_p χ(p) sgn(g p)`
  have hsum : mdiff (fun y => sgn (C y)) 1 S x = (-1) ^ m * ∑ p : Q m, chi p * sgn (g p) := by
    unfold mdiff mob
    rw [mul_sum]
    refine sum_nbij' (fun U k => decide (e k ∈ U)) φ ?_ ?_ ?_ ?_ ?_
    · intro U _; exact mem_univ _
    · intro p _; exact mem_powerset.mpr (φ_sub p)
    · intro U hU
      have hUS : U ⊆ S := mem_powerset.mp hU
      ext j
      constructor
      · intro hj
        obtain ⟨k, rfl⟩ := mem_φ' _ j hj
        have := (mem_φ _ k).mp hj
        simpa using this
      · intro hj
        have hjS := hUS hj
        have : j ∈ Set.range e := by
          rw [he, Finset.range_orderEmbOfFin]; exact hjS
        obtain ⟨k, rfl⟩ := this
        exact (mem_φ _ k).mpr (by simpa using hj)
    · intro p _
      funext k
      simp [mem_φ p k]
    · intro U hU
      have hUS : U ⊆ S := mem_powerset.mp hU
      have hφU : φ (fun k => decide (e k ∈ U)) = U := by
        ext j
        constructor
        · intro hj
          obtain ⟨k, rfl⟩ := mem_φ' _ j hj
          simpa using (mem_φ _ k).mp hj
        · intro hj
          have : j ∈ Set.range e := by
            rw [he, Finset.range_orderEmbOfFin]; exact hUS hj
          obtain ⟨k, rfl⟩ := this
          exact (mem_φ _ k).mpr (by simpa using hj)
      have hcard : #(univ.filter fun k => decide (e k ∈ U) = true) = #U := by
        rw [← card_map e.toEmbedding]
        exact congrArg card hφU
      simp only [hg, hP, hφU]
      rw [chi_eq_pow, hcard, neg_one_pow_sub (card_le_card hUS)]
      ring
  have hne : ∑ p : Q m, chi p * sgn (g p) ≠ 0 := by
    intro h0; apply h; rw [hsum, h0, mul_zero]
  obtain ⟨p, hp⟩ := huang_full_degree g hne
  refine ⟨P p, hp.trans (Nat.pow_le_pow_left ?_ 2)⟩
  -- the flipped vertices give distinct differently-coloured lattice neighbours of `P p`
  set B := univ.filter (fun i => g (flip p i) ≠ g p) with hB
  have hPe : ∀ (q : Q m) (k : Fin m), P q (e k) = x (e k) + (if q k = true then 1 else 0) := by
    intro q k
    simp only [hP, Pi.add_apply, vec, Pi.one_apply]
    congr 1
    by_cases hq : q k = true
    · rw [if_pos ((mem_φ q k).mpr hq), if_pos hq]
    · rw [if_neg (fun h' => hq ((mem_φ q k).mp h')), if_neg hq]
  have hPo : ∀ (q : Q m) (j : Fin d), (∀ k, e k ≠ j) → P q j = x j := by
    intro q j hj
    simp only [hP, Pi.add_apply, vec, Pi.one_apply]
    rw [if_neg (fun h' => by obtain ⟨k, hk⟩ := mem_φ' q j h'; exact hj k hk), add_zero]
  have hadj : ∀ i, LatticeAdj (P p) (P (flip p i)) := by
    intro i
    unfold LatticeAdj
    have hterm : ∀ j, (P p j - P (flip p i) j) ^ 2 = if e i = j then 1 else 0 := by
      intro j
      by_cases hj : ∃ k, e k = j
      · obtain ⟨k, rfl⟩ := hj
        rw [hPe, hPe]
        by_cases hki : k = i
        · subst hki
          simp only [flip, Function.update_self, if_true]
          cases p k <;> simp
        · rw [if_neg (fun h' => hki (e.injective h').symm)]
          simp only [flip, Function.update_of_ne hki]
          ring
      · push Not at hj
        rw [hPo _ _ hj, hPo _ _ hj, if_neg (hj i)]
        ring
    rw [sum_congr rfl (fun j _ => hterm j), sum_ite_eq]
    simp
  have hinj : Set.InjOn (fun i => P (flip p i)) (↑B : Set (Fin m)) := by
    intro i _ i' _ hii'
    by_contra hne'
    have h1 := congrFun hii' (e i)
    simp only at h1
    rw [hPe, hPe] at h1
    simp only [flip, Function.update_self, Function.update_of_ne hne'] at h1
    cases hpi : p i <;> simp [hpi] at h1
  have hmaps : ∀ i ∈ (↑B : Set (Fin m)),
      (fun i => P (flip p i)) i ∈ {y : Pt d | LatticeAdj (P p) y ∧ C y ≠ C (P p)} := by
    intro i hi
    simp only [coe_filter, hB, Set.mem_ofPred_eq, mem_univ, true_and] at hi
    exact ⟨hadj i, hi⟩
  have hfin : {y : Pt d | LatticeAdj (P p) y ∧ C y ≠ C (P p)}.Finite :=
    (finite_neighbours (P p)).subset fun y hy => hy.1
  have := Set.ncard_le_ncard_of_injOn _ hmaps hinj hfin
  rw [Set.ncard_coe_finset] at this
  exact this

/-! ## Main theorems -/

/-- **`s(C) ≥ √(deg G)`.** For any choice of (nonzero or not) axis steps `b`, let
`G(U) = ±C(∑_{i ∈ U} b_i e_i)` be the corner function on `{0,1}^d`. If its Möbius (top
multilinear) coefficient on `S` is nonzero, some lattice point has sensitivity `≥ √|S|`. -/
theorem sens_ge_sqrt_of_corner_coeff {d : ℕ} (C : Pt d → Bool) (b : Fin d → ℤ)
    (S : Finset (Fin d)) (hS : mob (fun U => sgn (C (vec b U))) S ≠ 0) :
    ∃ x : Pt d, Real.sqrt (#S : ℝ) ≤ sens C x := by
  have h1 : mdiff (fun y => sgn (C y)) b S 0 ≠ 0 := by
    unfold mdiff; simpa using hS
  obtain ⟨x, hx⟩ := exists_unit_mdiff_ne_zero b S _ 0 h1
  obtain ⟨y, hy⟩ := unit_cube_sens C S x hx
  refine ⟨y, ?_⟩
  rw [Real.sqrt_le_left (by positivity)]
  exact_mod_cast hy

/-- **Main theorem.** Every nontrivial 2-colouring `C` of `ℤ^d` has a lattice point `x` with
`d ≤ 3 · s_x(C)^4`, i.e. `s(C) ≥ (d/3)^{1/4}`. -/
theorem lattice_sensitivity_lower_bound {d : ℕ} (C : Pt d → Bool) (hC : NontrivialColoring C) :
    ∃ x : Pt d, d ≤ 3 * sens C x ^ 4 := by
  classical
  obtain ⟨hC0, hCax⟩ := hC
  choose b _ hb using hCax
  set F : Pt d → ℤ := fun y => sgn (C y) with hF
  set G : Finset (Fin d) → ℤ := fun U => F (vec b U) with hG
  -- a top coefficient of maximal order
  have hne : (univ.filter fun S : Finset (Fin d) => mob G S ≠ 0).Nonempty :=
    ⟨∅, by simp [hG, hF, hC0, sgn]⟩
  obtain ⟨S, hSmem, hSmax⟩ := exists_max_image _ (fun S : Finset (Fin d) => #S) hne
  have hS : mob G S ≠ 0 := (mem_filter.mp hSmem).2
  -- degree bound (Nisan–Szegedy type): `d ≤ 3 |S|^2`
  have hvec1 : ∀ i, vec b {i} = Pi.single i (b i) := by
    intro i; funext j
    by_cases hj : j = i
    · subst hj; simp [vec]
    · simp [vec, hj]
  have hdeg : d ≤ 3 * #S ^ 2 := by
    refine ns_bound (fun U => (G U : ℝ)) ?_ ?_ ?_ ?_
    · intro U
      rcases sgn_eq (C (vec b U)) with h | h <;> simp [hG, hF, h]
    · simp [hG, hF, hC0, sgn]
    · intro i; simp [hG, hF, hvec1, hb i, sgn]
    · intro T hT
      rw [mob_cast]
      by_contra hT0
      have := hSmax T (mem_filter.mpr ⟨mem_univ _, by exact_mod_cast hT0⟩)
      omega
  -- telescoping + unit cube + Huang
  obtain ⟨x, hx⟩ := sens_ge_sqrt_of_corner_coeff C b S hS
  refine ⟨x, ?_⟩
  have hx2 : (#S : ℝ) ≤ (sens C x : ℝ) ^ 2 :=
    (Real.sqrt_le_left (by positivity)).mp hx
  have hx2' : #S ≤ sens C x ^ 2 := by exact_mod_cast hx2
  calc d ≤ 3 * #S ^ 2 := hdeg
    _ ≤ 3 * (sens C x ^ 2) ^ 2 := by gcongr
    _ = 3 * sens C x ^ 4 := by ring

/-- **Main theorem, real form:** `s(C) ≥ (d/3)^{1/4}`. -/
theorem lattice_sensitivity_lower_bound_rpow {d : ℕ} (C : Pt d → Bool)
    (hC : NontrivialColoring C) :
    ∃ x : Pt d, ((d : ℝ) / 3) ^ ((1 : ℝ) / 4) ≤ sens C x := by
  obtain ⟨x, hx⟩ := lattice_sensitivity_lower_bound C hC
  refine ⟨x, ?_⟩
  have h1 : (d : ℝ) / 3 ≤ (sens C x : ℝ) ^ 4 := by
    rw [div_le_iff₀ (by norm_num)]
    have : (d : ℝ) ≤ 3 * (sens C x : ℝ) ^ 4 := by exact_mod_cast hx
    linarith
  calc ((d : ℝ) / 3) ^ ((1 : ℝ) / 4) ≤ ((sens C x : ℝ) ^ 4) ^ ((1 : ℝ) / 4) :=
        Real.rpow_le_rpow (by positivity) h1 (by norm_num)
    _ = sens C x := by
        rw [show ((1 : ℝ) / 4) = ((4 : ℕ) : ℝ)⁻¹ by norm_num]
        exact Real.pow_rpow_inv_natCast (by positivity) (by norm_num)

end LatticeSensitivity
