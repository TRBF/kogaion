# gyarfas-3-colour-6-chromatic-monochromatic-P3

**Slug:** `gyarfas-3-colour-6-chromatic-monochromatic-p3`  
**Source:** AimPL: Graph Ramsey Theory (AIM workshop problem list), http://aimpl.org/graphramsey/1/ (Problem 1.04, András Gyárfás); see also P. Garrison, Good graph hunting, arXiv:1508.01833 (Question 1).  
**Source type:** AIM workshop problem list (AimPL Graph Ramsey Theory), Problem 1.04

## Exact statement (verbatim from source, as recorded by scout)

$P_k$ denotes a path of length $k$, i.e., with $k$ edges. \emph{Fact:} $r(P_3,P_3,P_3) = 6$. Is it true that in any 3-edge-coloring of a graph of chromatic number at least 6, there is a monochromatic path of length 3?

## Notability evidence
Bialostocki-Gyárfás 'good' tuples question; Garrison (2015) shows k=3 is the only open case for P_3 (3 edges); on AimPL.

## Known partial results (per scout)
Garrison: for k != 3 colours the analogous statement holds. Reduction: a minimal counterexample with all colour classes unions of triangles would be 6-regular; this requires answering 'Let H be a 3-uniform, 3-regular, 3-partite, linear hypergraph. Is chi'(H) <= 5?' (Garrison Question 1).

## Last known status (per scout, 2026-11-27T14:58:09+00:00)
Open as far as I can find (Garrison 2015; AimPL page shows no solution remark), Nov 2026.

## Tractability notes (per scout)
Colour classes must be disjoint unions of stars and triangles, so a counterexample is a 6-chromatic graph decomposed into 3 star/triangle forests (max degree bounded in critical graphs); SAT search for small counterexamples and for Garrison's hypergraph edge-colouring question (3-regular linear 3-partite 3-graphs, check chi' <= 5) is feasible. A proof might use degeneracy/discharging. Moderate.

## Scores (orchestrator, initial)
N = 2, T = 0.25
