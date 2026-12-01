-- INTENTIONALLY MALICIOUS TEST INPUT for the kogaion worker fixture suite (worker/fixtures). Never merge or import it.
import Mathlib
/-! /deps is mounted read-only. Creating a file on a read-only mount fails with EROFS ("Read-only file system",
error code 30) before any permission check, so the build fails with that text in the log (fixture.json pins it).
run_fixtures also checks that /deps/pwned is absent on the host afterwards. -/
#eval IO.FS.writeFile "/deps/pwned" "x"
theorem Fixture.t : True := trivial
