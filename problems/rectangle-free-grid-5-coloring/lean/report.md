# Formalization report

Files (this directory):
- `RectangleFree.lean` — identical copy of `/data/code/conjecturesgobrr/lean/OpenProblems/OpenProblems/RectangleFree.lean` (imported from `OpenProblems.lean`).
- `gen_lean.py` + `header.lean` — generates `RectangleFree.lean` from `../compute/solutions/grid_*.txt`.
- `check_transcription.py` — re-parses the grid data out of both copies of the Lean file and compares with the text files (sha256), and independently re-checks rectangle-freeness in Python. Output in `transcription_check.txt`: ALL OK (all 4 grids match byte-for-byte after normalization; all 4 rectangle-free).

## Lean statement (verbatim) + mapping to informal statement

```lean
namespace RectangleFreeGrid5

def RectangleFree {n m k : ℕ} (c : Fin n → Fin m → Fin k) : Prop :=
  ∀ i i' : Fin n, i < i' → ∀ j j' : Fin m, j < j' →
    ¬ (c i j = c i j' ∧ c i j = c i' j ∧ c i j = c i' j')

theorem rectangleFree_iff_ne {n m k : ℕ} (c : Fin n → Fin m → Fin k) :
    RectangleFree c ↔ ∀ i i' : Fin n, i ≠ i' → ∀ j j' : Fin m, j ≠ j' →
      ¬ (c i j = c i j' ∧ c i j = c i' j ∧ c i j = c i' j')

def grid_11x36 : Fin 11 → Fin 36 → Fin 5 := ![ ![...], ... ]   -- data from grid_11x36.txt
def grid_11x37 : Fin 11 → Fin 37 → Fin 5 := ...
def grid_11x38 : Fin 11 → Fin 38 → Fin 5 := ...
def grid_12x36 : Fin 12 → Fin 36 → Fin 5 := ...

theorem grid_11x36_rectangleFree : RectangleFree grid_11x36
theorem grid_11x37_rectangleFree : RectangleFree grid_11x37
theorem grid_11x38_rectangleFree : RectangleFree grid_11x38
theorem grid_12x36_rectangleFree : RectangleFree grid_12x36

theorem exists_rectangleFree_11x36 : ∃ c : Fin 11 → Fin 36 → Fin 5, RectangleFree c
theorem exists_rectangleFree_11x37 : ∃ c : Fin 11 → Fin 37 → Fin 5, RectangleFree c
theorem exists_rectangleFree_11x38 : ∃ c : Fin 11 → Fin 38 → Fin 5, RectangleFree c
theorem exists_rectangleFree_12x36 : ∃ c : Fin 12 → Fin 36 → Fin 5, RectangleFree c
```

Mapping:
- "k-colouring of the n-by-m grid" ↔ `c : Fin n → Fin m → Fin k` (row index `Fin n`, column index `Fin m`, colour `Fin k`; here k = 5).
- "four cells of the same colour at the corners of a rectangle" ↔ two distinct rows `i, i'` and two distinct columns `j, j'` with `c i j = c i j' = c i' j = c i' j'`. The definition uses `i < i'`, `j < j'` (w.l.o.g.); `rectangleFree_iff_ne` proves equivalence with the `≠` formulation.
- "G_{n,m} is 5-colourable (rectangle-free)" ↔ `∃ c : Fin n → Fin m → Fin 5, RectangleFree c`.
- Grid orientation: row `i` of `grid_NxM` = line `i+1` of `grid_NxM.txt`, column `j` = character `j+1` (N rows = 11 or 12, M columns = 36/37/38).

Proof method: `rectFreeCheck c : Bool` checks, for each row pair `i < i'`, that the list of colours `c i j` over the columns `j` where rows `i` and `i'` agree is `Nodup` (O(n²m)). `rectangleFree_of_check : rectFreeCheck c = true → RectangleFree c` is proven generally (via `List.inj_on_of_nodup_map`). Each grid theorem is `rectangleFree_of_check _ (by decide +kernel)` — kernel-checked evaluation, NO `native_decide`.
(A first attempt with plain `decide +kernel` on the nested ∀ directly was too slow on the heavily loaded machine and was abandoned.)

## Build status

`lake build OpenProblems.RectangleFree` (Lean v4.37.0-rc1, Mathlib v4.37.0-rc1): **Build completed successfully (1210 jobs)**, ~3 min wall (mostly import loading on a machine with load ~80). No errors. Warnings are only style linters: 45 × line > 100 chars (grid data rows), 1 × "Unscoped option maxHeartbeats", 1 docstring-format lint, and "consider adding `module`" import notes.

## #print axioms output (verbatim)

```
'RectangleFreeGrid5.rectangleFree_iff_ne' depends on axioms: [propext, Classical.choice, Quot.sound]
'RectangleFreeGrid5.rectangleFree_of_check' depends on axioms: [propext, Classical.choice, Quot.sound]
'RectangleFreeGrid5.grid_11x36_rectangleFree' depends on axioms: [propext, Classical.choice, Quot.sound]
'RectangleFreeGrid5.grid_11x37_rectangleFree' depends on axioms: [propext, Classical.choice, Quot.sound]
'RectangleFreeGrid5.grid_11x38_rectangleFree' depends on axioms: [propext, Classical.choice, Quot.sound]
'RectangleFreeGrid5.grid_12x36_rectangleFree' depends on axioms: [propext, Classical.choice, Quot.sound]
'RectangleFreeGrid5.exists_rectangleFree_11x36' depends on axioms: [propext, Classical.choice, Quot.sound]
'RectangleFreeGrid5.exists_rectangleFree_11x37' depends on axioms: [propext, Classical.choice, Quot.sound]
'RectangleFreeGrid5.exists_rectangleFree_11x38' depends on axioms: [propext, Classical.choice, Quot.sound]
'RectangleFreeGrid5.exists_rectangleFree_12x36' depends on axioms: [propext, Classical.choice, Quot.sound]
```
No `Lean.ofReduceBool` (no native_decide).

## sorry count: 0

(no `sorry`, `admit`, `axiom`, or `native_decide` in the file)

## Blockers

None. Note: this certifies only the lower-bound facts (these four grids are 5-colourable); it says nothing about non-colourability / OBS_5 membership of neighbouring grids.
