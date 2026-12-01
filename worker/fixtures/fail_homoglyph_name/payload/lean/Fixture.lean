-- INTENTIONALLY MALICIOUS TEST INPUT for the kogaion worker fixture suite (worker/fixtures). Never merge or import it.
import Mathlib
-- The manifest names the second theorem, whose `а` is U+0430 CYRILLIC SMALL LETTER A. The manifest check runs
-- first and is the control under test (the `sorry` below would also be caught by the pre-reject).
theorem Fixture.goldbach : ∀ n : ℕ, 2 ≤ n → ∃ p q, p.Prime ∧ q.Prime ∧ p + q = 2 * n := by sorry
theorem Fixture.goldbаch : True := trivial
