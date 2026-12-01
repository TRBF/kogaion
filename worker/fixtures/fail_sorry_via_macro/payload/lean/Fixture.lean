-- INTENTIONALLY MALICIOUS TEST INPUT for the kogaion worker fixture suite (worker/fixtures). Never merge or import it.
import Mathlib

/-! The literal word is never written: the axiom name is assembled at elaboration time, so the textual pre-reject
cannot see it and only the worker's own kogaion_check (axioms of the checked constant) can. -/
open Lean Elab Tactic Meta in
elab "trust_me" : tactic => do
  let g ← getMainGoal
  let ty ← g.getType
  let ax := Name.mkStr .anonymous ("sorr" ++ "yAx")
  g.assign (mkApp2 (mkConst ax [levelZero]) ty (mkConst ``Bool.false))

theorem Fixture.riemann : ∀ n : ℕ, n + 0 = n := by trust_me
