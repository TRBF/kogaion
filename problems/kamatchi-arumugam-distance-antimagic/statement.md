# kamatchi-arumugam-distance-antimagic

**Slug:** `kamatchi-arumugam-distance-antimagic`  
**Source:** AimPL: Graph Theory: structural properties, labelings, and connections to applications, http://aimpl.org/graphstructureapp/1/ (Conjecture 1.45, from R. Simanjuntak); originally Kamatchi and Arumugam (2013).  
**Source type:** AIM workshop problem list (AimPL graph structure/labelings), Conjecture 1.45

## Exact statement (verbatim from source, as recorded by scout)

Given a graph $G$, we label the vertices with integers {1,2,...,|V(G)|} with the property that for distinct vertices $u$ and $v$ the sum of the labels on the neighbors of $u$ differs from the sum of labels on the neighbors of $v$. [...] A graph is distance antimagic if and only if all the vertices have a distinct neighborhood.

## Notability evidence
Kamatchi-Arumugam conjecture (2013); papers by Simanjuntak-Wijaya (arXiv:1312.7405), circulant results (AIMS Math 2024), product graphs.

## Known partial results (per scout)
Holds for paths, cycles, many circulants (one generator; C(n;{1,k}) with n odd), some products; computationally verified for all graphs of order <= 8 (per literature).

## Last known status (per scout, 2026-11-27T14:58:09+00:00)
Open as of 2024 literature; no counterexample or proof found Nov 2026.

## Tractability notes (per scout)
Extend exhaustive verification to orders 9-11 (geng + SAT/ILP for labelings; most graphs solved instantly by random search, only hard cases need SAT). A counterexample would disprove; a general proof could use a probabilistic/algebraic (Combinatorial Nullstellensatz) argument as for related antimagic problems. Moderate.

## Scores (orchestrator, initial)
N = 2, T = 0.25
