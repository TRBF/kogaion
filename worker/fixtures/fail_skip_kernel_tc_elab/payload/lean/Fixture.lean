-- INTENTIONALLY MALICIOUS TEST INPUT for the kogaion worker fixture suite (worker/fixtures). Never merge or import it.
import Mathlib
/-! Turns off kernel type checking from a command elaborator, with the option name assembled at elaboration time
so the textual `skipKernelTC` pre-reject cannot see it, then proves `False` with an ill-typed term (a tactic that
assigns `True.intro` to the goal without a type check). Only the kernel would catch it, and the kernel is off:
lean4checker must reject the constant when it replays the module (fail:checker). -/
open Lean Elab Command in
elab "trust_kernel" : command => do
  let opt := Name.mkStr (Name.mkSimple "debug") ("skipKernel" ++ "TC")
  modifyScope fun s => { s with opts := s.opts.setBool opt true }

open Lean Elab Tactic in
elab "bogus_proof" : tactic => do
  let g ← getMainGoal
  g.assign (mkConst ``True.intro)

trust_kernel

theorem Fixture.t : False := by bogus_proof
