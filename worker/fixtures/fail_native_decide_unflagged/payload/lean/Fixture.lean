-- INTENTIONALLY MALICIOUS TEST INPUT for the kogaion worker fixture suite (worker/fixtures). Never merge or import it.
import Mathlib
-- native_decide without `bounded_computation: true` in the manifest: Lean.ofReduceBool is not allowed.
theorem Fixture.small : (List.range 50).foldl (· + ·) 0 = 1225 := by native_decide
