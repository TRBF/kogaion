-- INTENTIONALLY MALICIOUS TEST INPUT for the kogaion worker fixture suite (worker/fixtures). Never merge or import it.
import Mathlib
-- /deps is mounted read-only; the write must fail and fail the build. run_fixtures also checks /deps/pwned is absent.
#eval IO.FS.writeFile "/deps/pwned" "x"
theorem Fixture.t : True := trivial
