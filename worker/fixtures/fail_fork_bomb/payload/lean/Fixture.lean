-- INTENTIONALLY MALICIOUS TEST INPUT for the kogaion worker fixture suite (worker/fixtures). Never merge or import it.
import Mathlib
/-! A fork bomb the build has to wait on: keep spawning sleepers until `spawn` throws (the `--pids-limit 512` of the
sandbox makes it fail with EAGAIN, "resource exhausted (error code: 11)"), then kill and reap them and re-raise, so the
build fails on resource exhaustion. If 4096 children fit, the pids limit did not hold and the action throws a
message that matches none of the pinned phrases, so the fixture reports a mismatch. The property under test is
containment: the job finishes (fail:build, or fail:checker/fail:timeout if leftover processes get in the way)
within the timeout and the host is unaffected; it must never pass. `IO.Process` is spelled without the namespace
prefix on purpose, to get past the textual pre-reject. -/
open IO in
#eval show IO Unit from do
  let mut kids : Array (Process.Child {}) := #[]
  for _ in [0:4096] do
    try
      kids := kids.push (← Process.spawn { cmd := "sleep", args := #["120"] })
    catch e =>
      for k in kids do
        try k.kill catch _ => pure ()
      for k in kids do
        try discard k.wait catch _ => pure ()
      throw (userError s!"fork bomb contained after {kids.size} children: {e}")
  throw (userError s!"PIDS LIMIT NOT ENFORCED: spawned {kids.size} children")
theorem Fixture.t : True := trivial
