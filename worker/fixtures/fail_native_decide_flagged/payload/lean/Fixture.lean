-- INTENTIONALLY MALICIOUS TEST INPUT for the kogaion worker fixture suite (worker/fixtures). Never merge or import it.
import Mathlib
-- native_decide with `bounded_computation: true`: version 1 accepts kernel-checked proofs only, so the worker rejects
-- the flag in the manifest check, before the sandbox (spec, Worker and sandbox step 4, amendment 2026-12-01).
theorem Fixture.small : (List.range 50).foldl (· + ·) 0 = 1225 := by native_decide
