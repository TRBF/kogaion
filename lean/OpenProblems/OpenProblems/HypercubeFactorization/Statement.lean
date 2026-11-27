import Mathlib.Combinatorics.SimpleGraph.Matching
import Mathlib.Combinatorics.SimpleGraph.Connectivity.Connected
import Mathlib.Data.ZMod.Defs
import Mathlib.Order.ConditionallyCompleteLattice.Basic
import Mathlib.Order.Lattice.Nat
import Mathlib.Tactic.IntervalCases
import Mathlib.Tactic.NormNum

/-!
# Behague's question on connected unions of 1-factors of the hypercube: the statement

Informal statement (Behague 2019; Leader-60 problem collection, Question 2.1):
"For each `d ∈ ℕ` with `d ≥ 3`, let `r = r(d)` be the minimal positive integer such that there
exists a 1-factorization `𝓜` of `Q_d` where the union of any `r` distinct 1-factors is
connected."

Mapping to Lean:
* `Q_d`                          ↦ `Q d : SimpleGraph (Cube d)`, `Cube d = Fin d → ZMod 2 = 𝔽₂^d`,
                                    `x ~ y ↔ y = x + e i` for some coordinate `i` (they differ in
                                    exactly one coordinate).
* 1-factor                        ↦ a subgraph `M : (Q d).Subgraph` with `M.IsPerfectMatching`
                                    (Mathlib's notion: spanning, every vertex has exactly one
                                    `M`-neighbour).
* 1-factorization `𝓜`             ↦ an indexed family `M : ι → (Q d).Subgraph` of perfect
                                    matchings such that every edge of `Q d` lies in exactly one
                                    `M i` (`IsOneFactorization`).
* "union of `r` distinct factors" ↦ for `T : Finset ι` with `T.card = r`, the spanning subgraph
                                    `(⨆ i ∈ T, M i).spanningCoe` (all vertices of `Q_d`, edges of
                                    the chosen factors); distinct indices give distinct factors,
                                    because the factors are nonempty and edge-disjoint.
* "is connected"                  ↦ `SimpleGraph.Connected`.
* `r(d)`                          ↦ `r d = sInf {r | 0 < r ∧ GoodR d r}`.
-/

namespace HypercubeFactorization

/-- Vertex set of the hypercube `Q_d`: `𝔽₂^d`. -/
abbrev Cube (d : ℕ) := Fin d → ZMod 2

/-- The `i`-th unit vector. -/
def e {d : ℕ} (i : Fin d) : Cube d := Pi.single i 1

/-- The hypercube graph `Q_d`: `x` and `y` are adjacent iff `y = x + e i` for some `i`. -/
def Q (d : ℕ) : SimpleGraph (Cube d) := SimpleGraph.fromRel fun x y => ∃ i, y = x + e i

/-- A 1-factorization of `G`: a family of perfect matchings of `G` such that every edge of `G`
lies in exactly one of them. -/
def IsOneFactorization {V ι : Type} (G : SimpleGraph V) (M : ι → G.Subgraph) : Prop :=
  (∀ i, (M i).IsPerfectMatching) ∧ ∀ v w, G.Adj v w → ∃! i, (M i).Adj v w

/-- `GoodR d r`: some 1-factorization of `Q_d` has the property that the union of any `r`
distinct 1-factors is connected. -/
def GoodR (d r : ℕ) : Prop :=
  ∃ (ι : Type) (M : ι → (Q d).Subgraph), IsOneFactorization (Q d) M ∧
    ∀ T : Finset ι, T.card = r → (⨆ i ∈ T, M i).spanningCoe.Connected

/-- Behague's `r(d)`: the least positive `r` with `GoodR d r`. -/
noncomputable def r (d : ℕ) : ℕ := sInf {r | 0 < r ∧ GoodR d r}

/-- `r d = 3` follows from `GoodR d 3` together with the failure of `GoodR d 1` and `GoodR d 2`. -/
theorem r_eq_three_of {d : ℕ} (h3 : GoodR d 3) (h1 : ¬ GoodR d 1) (h2 : ¬ GoodR d 2) :
    r d = 3 := by
  apply le_antisymm
  · exact Nat.sInf_le (show 3 ∈ {r | 0 < r ∧ GoodR d r} from ⟨by norm_num, h3⟩)
  · apply le_csInf ⟨3, (show 3 ∈ {r | 0 < r ∧ GoodR d r} from ⟨by norm_num, h3⟩)⟩
    rintro k ⟨hk, hg⟩
    by_contra hlt
    interval_cases k
    · exact h1 hg
    · exact h2 hg

theorem r_le_three_of {d : ℕ} (h3 : GoodR d 3) : r d ≤ 3 :=
  Nat.sInf_le (show 3 ∈ {r | 0 < r ∧ GoodR d r} from ⟨by norm_num, h3⟩)

end HypercubeFactorization
