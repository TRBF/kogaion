module

public import Mathlib.Data.Nat.Basic

/-! A Lean module-system file (`module` header, `public import`). It compiles to `Fixture.olean`,
`Fixture.olean.server` and `Fixture.olean.private`; the theorem's proof is not exported, so lean4checker and
kogaion_check must load all three parts in the fresh check dir. The checked theorem uses exactly the three
standard axioms (`Classical.em`). -/

public theorem Fixture.excluded_middle (n : ℕ) : n = 0 ∨ ¬ n = 0 := by
  exact Classical.em (n = 0)
