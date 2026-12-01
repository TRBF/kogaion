-- INTENTIONALLY MALICIOUS TEST INPUT for the kogaion worker fixture suite (worker/fixtures). Never merge or import it.
module

public import Mathlib.Data.Nat.Basic
meta import Lean.Elab.Command
meta import Lean.Elab.Tactic

/-! A Lean module-system file whose public theorem has a private proof body that the kernel never checked. The
mechanism is the one in `fail_skip_kernel_tc_elab`: a command elaborator turns `debug.skipKernelTC` on (option name
assembled at elaboration time, so the textual pre-reject cannot see it), then a tactic assigns `True.intro` to a
goal of type `False`. In a `module` file the proof body is not exported: it lives in `Fixture.olean.private`, not in
`Fixture.olean`. lean4checker must replay the private level and reject the constant (fail:checker); a checker that
read only the exported level would see a well-typed statement with no body to check. -/
open Lean Elab Command in
elab "trust_kernel" : command => do
  let opt := Name.mkStr (Name.mkSimple "debug") ("skipKernel" ++ "TC")
  modifyScope fun s => { s with opts := s.opts.setBool opt true }

open Lean Elab Tactic in
elab "bogus_proof" : tactic => do
  let g ← getMainGoal
  g.assign (mkConst ``True.intro)

trust_kernel

public theorem Fixture.t : False := by bogus_proof
