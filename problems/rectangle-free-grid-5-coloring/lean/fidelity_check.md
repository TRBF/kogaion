# Lean statement-fidelity check: RectangleFree.lean (Section 6.4)

File: /data/code/conjecturesgobrr/lean/OpenProblems/OpenProblems/RectangleFree.lean
Verdict: **FAITHFUL**

## (1) Definition
`RectangleFree c := ∀ i i' : Fin n, i < i' → ∀ j j' : Fin m, j < j' → ¬(c i j = c i j' ∧ c i j = c i' j ∧ c i j = c i' j')`.
The three equalities force all four corners equal. This is exactly the FGGP condition (corners (a,b),(a+c1,b),(a,b+c2),(a+c1,b+c2), c1,c2 ≥ 1): take i=a, i'=a+c1, j=b, j'=b+c2. Restricting to i<i', j<j' loses nothing; `rectangleFree_iff_ne` (a proved theorem) shows equivalence with the version over all i≠i', j≠j'.

## (2) Colours
`∃ c : Fin n → Fin m → Fin 5, RectangleFree c` = "there is a map from the cells to a set of 5 colours with no monochromatic rectangle". In FGGP a c-colouring is any map G_{n,m} → [c], not necessarily surjective, so this matches. (All four grids use all 5 colours anyway.)

## (3) Soundness / trust
- `rectangleFree_of_check` is a `theorem`, proved for all n, m, k and all c: `rectFreeCheck c = true → RectangleFree c`. The proof is correct: if a rectangle exists then j and j' both pass the filter (rows i and i' agree there) and give the same value under `c i`, which contradicts `Nodup` via `List.inj_on_of_nodup_map`.
- Each `grid_*_rectangleFree` is `rectangleFree_of_check _ (by decide +kernel)`, so the kernel itself checks the Bool `rectFreeCheck grid = true`.
- grep finds no `native_decide`, `ofReduceBool`, `sorry`, `axiom`, `implemented_by`, `extern` or `unsafe`.
- The .olean (20:01:00) is newer than the source (19:57:59).

`#print axioms` output (fresh file importing the module, run with `lake env lean`):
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
These are only the standard axioms. `Lean.ofReduceBool` does not appear.

## (4) Dimensions
The statements are `∃ c : Fin 11 → Fin 36 → Fin 5`, `Fin 11 → Fin 37`, `Fin 11 → Fin 38` and `Fin 12 → Fin 36` (all with `Fin 5` colours). `![..]` literals have length-indexed types, so a wrong row or column count would not typecheck.

An independent Python check parsed the Lean literals and found:
- the shapes are 11x36, 11x37, 11x38 and 12x36;
- all entries are in 0..4, so no numeral wraps mod 5;
- brute force over all row pairs and column pairs finds 0 monochromatic rectangles;
- the literals match compute/solutions/grid_*.txt exactly.

The rows-vs-columns orientation does not matter, because G_{n,m} is c-colourable iff G_{m,n} is (transpose). So 11x36 here certifies both 11x36 and 36x11.

## (5) Other weakenings
None found. `RectangleFree` is generic and is not specialised in any way that could make it vacuous. Its hypotheses `i < i'` and `j < j'` are satisfiable here, since n ≥ 2 and m ≥ 2.

Scope note: these theorems certify only 5-colourability (upper-side/positive results) of these four grids. On their own they do not establish OBS_5 membership. That also needs the non-5-colourability of the obstruction grid itself, which these files do not prove. Any claim beyond "G_{n,m} is 5-colourable" needs separate evidence.
