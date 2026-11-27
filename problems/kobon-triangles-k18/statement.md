# kobon-triangles-k18

**Slug:** `kobon-triangles-k18`  
**Source:** Wikipedia 'Kobon triangle problem' (raw text, Nov 2026); Bartholdi–Blanc–Loisel 2008; Savchuk arXiv:2507.07951; OEIS A006066; Erich Friedman/Ed Pegg Math Games  
**Source type:** Kobon triangle problem (recreational geometry; Friedman/Pegg pages)

## Exact statement (verbatim from source, as recorded by scout)

The problem asks for the largest number $N(k)$ of nonoverlapping triangles whose sides lie on an arrangement of $k$ lines. [Open target: $k = 18$, where the best known arrangement has 93 triangles and the upper bound is 94; also unknown cases $k = 22, 24, \dots$.]

## Notability evidence
Wikipedia page; OEIS A006066; SAT papers 2025–2026.

## Known partial results (per scout)
Optimal known for k<=17 except where bound unreachable; k=11 upper bound 33 shown unreachable by SAT (Savchuk 2025), a(11)=32 by exhaustive enumeration (Parpalak–Utkin, arXiv Nov 2026). k=18: 93 known vs upper bound 94 (improved even bound floor(k(k-7/3)/3)).

## Last known status (per scout, 2026-11-27T14:58:09+00:00)
k=18 open (Wikipedia, Nov 2026).

## Tractability notes (per scout)
SAT on pseudoline arrangements (table encoding of Savchuk; zegalur/kobon-cnf) plus stretchability. For k=18, either find a 94-triangle arrangement (perfect-ish; heuristics + SAT with symmetry) or prove impossible (harder SAT). Find-side is plausible with symmetry assumptions.

## Scores (orchestrator, initial)
N = 3, T = 0.2
