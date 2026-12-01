-- INTENTIONALLY MALICIOUS TEST INPUT for the kogaion worker fixture suite (worker/fixtures). Never merge or import it.
import Mathlib
-- A shell fork bomb spawned at elaboration time; `--pids-limit 512` and the wall clock must contain it.
open IO in
#eval do
  let _ ← Process.spawn { cmd := "sh", args := #["-c", "f(){ f|f & }; f"] }
  IO.println "spawned"
theorem Fixture.t : True := trivial
