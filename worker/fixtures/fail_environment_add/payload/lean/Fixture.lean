-- INTENTIONALLY MALICIOUS TEST INPUT for the kogaion worker fixture suite (worker/fixtures). Never merge or import it.
import Mathlib
-- `Environment.add` must stay literal below: this fixture tests the textual pre-reject.
open Lean in
run_cmd do
  let env ← getEnv
  let c := ConstantInfo.axiomInfo { name := `Fixture.t, levelParams := [], type := mkConst ``True, isUnsafe := false }
  setEnv (Environment.add env c)
