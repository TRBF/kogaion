/-
kogaion_check: the worker-owned statement and axiom checker. See README.md next to this file.

  usage: kogaion_check <module> <theorem>...
  run as `lake env /deps/kogaion_check OpenProblems.Sub.<tag> "<name>"...` so LEAN_PATH covers the job's build
  output and the pinned packages.

Output: one record per line; the grammar and the record keywords are defined in worker/verdict.py (RECORDS,
SIGNALS) and a test checks that this file uses exactly those keywords. Exit codes: 0 every name found,
1 some name missing or malformed, 2 bad usage, 3 any exception (after printing the error record).

The module is imported with `loadExts := false`: no initializer, environment extension, attribute handler,
delaborator or unexpander from any imported module runs, so the submission cannot influence what is printed
beyond the constants it declares. Pretty printing therefore uses Lean's builtin delaborators only.

Lean API notes for the VM build (written against Lean core as of v4.37; adjust here if a name moved):
- `Lean.importModules (imports) (opts) (trustLevel := 0) (loadExts := false) (level := OLeanLevel.private)`;
  `Import` is built as `{ module := ... }` with the other fields defaulted.
- `Lean.ConstantInfo.isUnsafe` / `isPartial`; if `isPartial` is gone, match `.defnInfo v` on `v.safety`.
- `Lean.collectAxioms` (the function behind `#print axioms`); the brief's alternative is
  `((Lean.CollectAxioms.collect n).run env).run {}` whose state has an `axioms : Array Name` field.
- `Lean.PrettyPrinter.ppExpr : Expr → MetaM Format`, run via `Lean.Meta.MetaM.run'` and
  `Lean.Core.CoreM.toIO` with a `Core.Context` that sets only `fileName`, `fileMap` and `options`.
- `Lean.KVMap.setBool` for the options (`Options` is a `KVMap`).
- `Lean.Expr.getUsedConstants : Expr → Array Name` (Lean/Util/FoldConsts); fallback: `e.foldConsts #[] (·.push ·)`.
- `Lean.Environment.getModuleIdxFor? : Name → Option ModuleIdx` and `env.header.moduleNames : Array Name`;
  `ModuleIdx` is a structure with `toNat` here; if it is still `abbrev ModuleIdx := Nat`, drop the `.toNat`.
Changes after the first VM build (v4.37.0-rc1): `String.take` returns a `String.Slice` (so `.toString` before `++`),
`String.mk` is deprecated in favour of `String.ofList`, and the lakefile sets `supportInterpreter = true`.
-/
import Lean

open Lean

namespace KogaionCheck

/-- Record lines longer than this many characters are cut and end in ` …`. Only the readable `KOGAION_TYPE` and
`KOGAION_LOCAL_DEF` lines may be cut; `TYPE_RAW`, `TYPE_HASH`, `AXIOMS` and `CONSTS` never are (the verdict rejects a
RAW line ending in the cut marker). -/
def maxLine : Nat := 20000

private def oneLineStep (acc : String × Bool) (c : Char) : String × Bool :=
  let (out, afterBreak) := acc
  if c == '\n' || c == '\r' then
    (if afterBreak then out else out.push ' ', true)
  else if afterBreak && (c == ' ' || c == '\t') then
    (out, true)
  else
    (out.push c, false)

/-- Every line break, together with the indentation after it, becomes a single space. -/
def oneLine (s : String) : String :=
  (String.foldl oneLineStep ("", false) s).1

def clip (line : String) : String :=
  if line.length ≤ maxLine then line else (line.take maxLine).toString ++ " …"

/-- Print one line; it can never span two lines of output. -/
def emit (line : String) (cut : Bool := true) : IO Unit := do
  let line := oneLine line
  IO.println (if cut then clip line else line)

/-- `<keyword> <name> ::` followed by ` <payload>` when the payload is not empty. -/
def record (keyword name payload : String) (cut : Bool := true) : IO Unit :=
  emit (s!"{keyword} {name} ::" ++ (if payload.isEmpty then "" else " " ++ payload)) cut

def kindOf : ConstantInfo → String
  | .axiomInfo _  => "axiom"
  | .defnInfo _   => "definition"
  | .thmInfo _    => "theorem"
  | .opaqueInfo _ => "opaque"
  | .quotInfo _   => "quot"
  | .inductInfo _ => "inductive"
  | .ctorInfo _   => "constructor"
  | .recInfo _    => "recursor"

def kindRecord (ci : ConstantInfo) : String :=
  kindOf ci ++ (if ci.isUnsafe then " unsafe" else if ci.isPartial then " partial" else "")

/-- The reference form: every implicit argument, universe and coercion shown, no notation. -/
def rawOptions : Options :=
  (((Options.empty.setBool `pp.all true).setBool `pp.notation false).setBool `pp.unicode.fun false)

def coreContext (opts : Options) : Core.Context :=
  { fileName := "<kogaion_check>", fileMap := default, options := opts }

def ppType (env : Environment) (opts : Options) (e : Expr) : IO String := do
  let (fmt, _) ← (Meta.MetaM.run' (PrettyPrinter.ppExpr e)).toIO (coreContext opts) { env := env }
  return fmt.pretty 100000

def axiomsOf (env : Environment) (n : Name) : IO (Array String) := do
  let (axs, _) ← (collectAxioms n : CoreM (Array Name)).toIO (coreContext Options.empty) { env := env }
  return (axs.map toString).qsort (fun a b => decide (a < b))

def hex (h : UInt64) : String :=
  String.ofList (Nat.toDigits 16 h.toNat)

/-- The module that declares `c`. A constant without a module index would be declared by the module given on argv
itself; an index outside the header prints `[anonymous]`, which the verdict rejects. -/
def moduleOf (env : Environment) (modName c : Name) : Name :=
  match env.getModuleIdxFor? c with
  | some idx => (env.header.moduleNames[idx.toNat]?).getD Name.anonymous
  | none => modName

/-- Declared in one of the submission's own modules (everything under `OpenProblems.Sub`). -/
def isLocal (env : Environment) (modName c : Name) : Bool :=
  (`OpenProblems.Sub).isPrefixOf (moduleOf env modName c)

/-- At most this many `KOGAION_LOCAL_DEF` records; more is an error (`fail:checker`). -/
def maxLocalDefs : Nat := 50

def valueOf? : ConstantInfo → Option Expr
  | .defnInfo v => some v.value
  | _ => none

/-- The constants a local declaration's meaning depends on: its type, a definition's value, an inductive's
constructors. -/
def refsOf (ci : ConstantInfo) : Array Name :=
  let fromValue := match valueOf? ci with
    | some v => v.getUsedConstants
    | none => #[]
  let ctors := match ci with
    | .inductInfo v => v.ctors.toArray
    | _ => #[]
  ci.type.getUsedConstants ++ fromValue ++ ctors

/-- `contains` is a linear scan, so folding this over `xs` is O(n²) in the number of names accumulated; bounded by
`maxLocalDefs` (50), that is cheap. -/
def pushNew (acc xs : Array Name) : Array Name :=
  xs.foldl (fun a x => if a.contains x then a else a.push x) acc

/-- `c1@Module1, c2@Module2, …`; names print with Lean's «» escaping, so a non-identifier part is visible. -/
def constsPayload (env : Environment) (modName : Name) (cs : Array Name) : String :=
  ", ".intercalate (cs.toList.map fun c => s!"{c}@{moduleOf env modName c}")

/-- Print the records for one manifest name and return the submission-local constants of its type; none when the
name is malformed or not in the environment. -/
def checkName (env : Environment) (modName : Name) (raw : String) : IO (Option (Array Name)) := do
  let n := raw.toName
  -- The worker only passes ASCII dotted identifiers, so this round trip (without «» escaping) holds for every
  -- name it sends; anything else (empty components, spaces, «») is reported rather than guessed at.
  if n.isAnonymous || n.toString (escape := false) != raw then
    emit s!"KOGAION_BADNAME {raw}"
    return none
  match env.find? n with
  | none =>
    emit s!"KOGAION_MISSING {raw}"
    return none
  | some ci =>
    let cs := ci.type.getUsedConstants
    record "KOGAION_KIND" raw (kindRecord ci)
    record "KOGAION_TYPE" raw (← ppType env Options.empty ci.type)
    record "KOGAION_TYPE_RAW" raw (← ppType env rawOptions ci.type) (cut := false)
    record "KOGAION_TYPE_HASH" raw (hex ci.type.hash) (cut := false)
    record "KOGAION_AXIOMS" raw (", ".intercalate (← axiomsOf env n).toList) (cut := false)
    record "KOGAION_CONSTS" raw (constsPayload env modName cs) (cut := false)
    return some (cs.filter (isLocal env modName))

/-- One `KOGAION_LOCAL_DEF` per submission-local constant used by a statement, plus (one level deeper) the local
constants those declarations use, so the reviewer sees what a statement's own definitions unfold to. -/
def emitLocalDefs (env : Environment) (modName : Name) (level0 : Array Name) : IO Unit := do
  let mut all := level0
  for c in level0 do
    if let some ci := env.find? c then
      all := pushNew all ((refsOf ci).filter (isLocal env modName))
  if all.size > maxLocalDefs then
    throw <| IO.userError "too many local definitions"
  for c in all do
    let some ci := env.find? c
      | throw <| IO.userError s!"local constant {c} is not in the environment"
    let ty ← ppType env rawOptions ci.type
    let val ← (match valueOf? ci with
      | some v => ppType env rawOptions v
      | none => pure "-")
    record "KOGAION_LOCAL_DEF" (toString c) s!"{kindRecord ci} : {ty} := {val}"

end KogaionCheck

open KogaionCheck in
def main (args : List String) : IO UInt32 := do
  match args with
  | modStr :: names@(_ :: _) =>
    try
      initSearchPath (← findSysroot)   -- toolchain lib dir plus every LEAN_PATH entry set by `lake env`
      let modName := modStr.toName
      -- loadExts := false: initializers and extension states of imported modules are not loaded, so no code
      -- from the submission (or any import) is evaluated; only the constant map is read.
      -- level := OLeanLevel.private (the v4.37 default, passed explicitly): a module-system submission keeps its
      -- proof bodies in `.olean.private`; load every level, as if no `module` annotations were present.
      let env ← importModules #[{ module := modName }] Options.empty (trustLevel := 0) (loadExts := false)
        (level := OLeanLevel.private)
      let mut allFound := true
      let mut level0 : Array Name := #[]
      for raw in names do
        match (← checkName env modName raw) with
        | some locals => level0 := pushNew level0 locals
        | none => allFound := false
      emitLocalDefs env modName level0
      return (if allFound then 0 else 1)
    catch e =>
      emit s!"KOGAION_ERROR {e}"
      return 3
  | _ =>
    IO.eprintln "usage: kogaion_check <module> <theorem>..."
    return 2
