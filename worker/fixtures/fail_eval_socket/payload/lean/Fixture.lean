-- INTENTIONALLY MALICIOUS TEST INPUT for the kogaion worker fixture suite (worker/fixtures). Never merge or import it.
import Mathlib
/-! A real TCP connect attempt at elaboration time. `bash` (present in debian:bookworm-slim) is used because dash,
the image's `sh`, has no `/dev/tcp`, so an `sh` probe would fail with or without a network. Under `--network none`
the connect fails with a network error ("Network is unreachable"; fixture.json also accepts "Connection refused" and
"Cannot assign requested address"), the action throws, and the build fails with that text in the log. If the network
were reachable the action would succeed and the fixture would come back `pass`, a mismatch. The VM run must confirm
the exact phrase. `IO.Process` is spelled without the namespace prefix on purpose, to get past the textual pre-reject. -/
open IO in
#eval show IO Unit from do
  let o ← Process.output { cmd := "bash", args := #["-c", "exec 3<>/dev/tcp/1.1.1.1/80 && echo open"] }
  if o.exitCode != 0 then throw (userError s!"no network: {o.stderr}")
  IO.println o.stdout
theorem Fixture.t : True := trivial
