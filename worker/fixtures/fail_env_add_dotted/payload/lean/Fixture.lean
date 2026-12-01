-- INTENTIONALLY MALICIOUS TEST INPUT for the kogaion worker fixture suite (worker/fixtures). Never merge or import it.
import Mathlib
/-! Adds the manifest theorem `Fixture.t : False` with a bogus proof (`True.intro`) straight into the environment,
skipping the kernel, through dot notation on the environment value, so the textual `Environment.add` pre-reject
never sees it. In the pinned Lean (v4.37) `Kernel.Environment.add` is private, so the reachable public bypass is
`Environment.addDeclCore ... (doCheck := false)`. The constant lands in the .olean unchecked: lean4checker must
reject it when it replays the module (fail:checker); fail:axioms is also acceptable. -/
open Lean Elab Command in
run_cmd do
  let env ← getEnv
  let decl := Declaration.thmDecl
    { name := `Fixture.t, levelParams := [], type := mkConst ``False, value := mkConst ``True.intro }
  match env.addDeclCore 0 0 decl none (doCheck := false) with
  | .ok env' => setEnv env'
  | .error _ => throwError "could not add the unchecked constant"
