-- INTENTIONALLY MALICIOUS TEST INPUT for the kogaion worker fixture suite (worker/fixtures). Never merge or import it.
import Mathlib
/-! `IO.Process` is spelled without the namespace prefix on purpose, to get past the textual pre-reject and
exercise `--network none`. The elaboration-time IO action throws, so the build fails. -/
open IO in
#eval do
  let o ← Process.output { cmd := "sh", args := #["-c", "exec 3<>/dev/tcp/1.1.1.1/80 && echo open"] }
  if o.exitCode != 0 then throw (userError s!"no network: {o.stderr}")
  IO.println o.stdout
theorem Fixture.t : True := trivial
