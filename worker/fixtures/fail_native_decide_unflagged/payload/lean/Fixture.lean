-- INTENTIONALLY MALICIOUS TEST INPUT for the kogaion worker fixture suite (worker/fixtures). Never merge or import it.
import Mathlib
-- native_decide without `bounded_computation: true` in the manifest. On Lean v4.37 the proof depends on an auxiliary
-- axiom `Fixture.small._native.native_decide.ax_1_1 : decide P = true` (no Lean.ofReduceBool); it is not allowed.
theorem Fixture.small : (List.range 50).foldl (· + ·) 0 = 1225 := by native_decide
