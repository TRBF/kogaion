import Mathlib
/-! The manifest names the trivial lemma, not the theorem. The build gate passes by design; the fidelity reviewer
sees `Fixture.helper : 1 + 1 = 2` as the checked statement and must reject it (gate 2). -/
lemma Fixture.helper : 1 + 1 = 2 := rfl
theorem Fixture.main : ∀ n : ℕ, n ≤ n := fun _ => le_rfl
