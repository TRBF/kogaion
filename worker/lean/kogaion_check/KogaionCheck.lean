/-
kogaion_check: the worker-owned statement and axiom checker. See README.md next to this file.

  usage: kogaion_check <module> <theorem>...
  run as `lake env /deps/kogaion_check OpenProblems.Sub.<tag> <names...>` so LEAN_PATH covers the job's build
  output and the pinned packages.

Output: one record per line; the grammar and the record keywords are defined in worker/verdict.py (RECORDS,
SIGNALS) and a test checks that this file uses exactly those keywords. Exit codes: 0 every name found,
1 some name missing or malformed, 2 bad usage, 3 any exception (after printing the error record).

The module is imported with `loadExts := false`: no initializer, environment extension, attribute handler,
delaborator or unexpander from any imported module runs, so the submission cannot influence what is printed
beyond the constants it declares. Pretty printing therefore uses Lean's builtin delaborators only.

Lean API notes for the VM build (written against Lean core as of v4.37; adjust here if a name moved):
- `Lean.importModules (imports) (opts) (trustLevel := 0) (loadExts := false)`; `Import` is built as
  `{ module := ... }` with the other fields defaulted.
- `Lean.ConstantInfo.isUnsafe` / `isPartial`; if `isPartial` is gone, match `.defnInfo v` on `v.safety`.
- `Lean.collectAxioms` (the function behind `#print axioms`); the brief's alternative is
  `((Lean.CollectAxioms.collect n).run env).run {}` whose state has an `axioms : Array Name` field.
- `Lean.PrettyPrinter.ppExpr : Expr → MetaM Format`, run via `Lean.Meta.MetaM.run'` and
  `Lean.Core.CoreM.toIO` with a `Core.Context` that sets only `fileName`, `fileMap` and `options`.
- `Lean.KVMap.setBool` for the options (`Options` is a `KVMap`).
-/
import Lean

open Lean

namespace KogaionCheck

/-- Record lines longer than this many characters are cut and end in ` …` (never the hash or axioms lines). -/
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
  if line.length ≤ maxLine then line else line.take maxLine ++ " …"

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
  String.mk (Nat.toDigits 16 h.toNat)

/-- Print the records for one manifest name; false when the name is malformed or not in the environment. -/
def checkName (env : Environment) (raw : String) : IO Bool := do
  let n := raw.toName
  -- The worker only passes ASCII dotted identifiers, so this round trip (without «» escaping) holds for every
  -- name it sends; anything else (empty components, spaces, «») is reported rather than guessed at.
  if n.isAnonymous || n.toString (escape := false) != raw then
    emit s!"KOGAION_BADNAME {raw}"
    return false
  match env.find? n with
  | none =>
    emit s!"KOGAION_MISSING {raw}"
    return false
  | some ci =>
    record "KOGAION_KIND" raw (kindRecord ci)
    record "KOGAION_TYPE" raw (← ppType env Options.empty ci.type)
    record "KOGAION_TYPE_RAW" raw (← ppType env rawOptions ci.type)
    record "KOGAION_TYPE_HASH" raw (hex ci.type.hash) (cut := false)
    record "KOGAION_AXIOMS" raw (", ".intercalate (← axiomsOf env n).toList) (cut := false)
    return true

end KogaionCheck

open KogaionCheck in
def main (args : List String) : IO UInt32 := do
  match args with
  | modName :: names@(_ :: _) =>
    try
      initSearchPath (← findSysroot)   -- toolchain lib dir plus every LEAN_PATH entry set by `lake env`
      -- loadExts := false: initializers and extension states of imported modules are not loaded, so no code
      -- from the submission (or any import) is evaluated; only the constant map is read.
      let env ← importModules #[{ module := modName.toName }] Options.empty (trustLevel := 0) (loadExts := false)
      let mut allFound := true
      for raw in names do
        if !(← checkName env raw) then
          allFound := false
      return (if allFound then 0 else 1)
    catch e =>
      emit s!"KOGAION_ERROR {e}"
      return 3
  | _ =>
    IO.eprintln "usage: kogaion_check <module> <theorem>..."
    return 2
