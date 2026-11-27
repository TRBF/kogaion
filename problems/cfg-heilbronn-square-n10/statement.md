# cfg-heilbronn-square-n10

**Slug:** `cfg-heilbronn-square-n10`  
**Source:** Croft–Falconer–Guy, Unsolved Problems in Geometry, problem F? (Heilbronn's problem); MathWorld 'Heilbronn Triangle Problem'; Sudermann-Merx arXiv:2603.11107  
**Source type:** Croft–Falconer–Guy (Heilbronn problem) / Erich Friedman Packing Center 'Heilbronn problem' — small-n case

## Exact statement (verbatim from source, as recorded by scout)

Heilbronn triangle problem in the unit square: place $n$ points in the unit square so as to maximize the minimum area of a triangle determined by three of them; let $H_n$ be the optimum. [Open target: prove the Comellas–Yebra configuration is optimal for $n = 10$ (and determine $H_{11}$).]

## Notability evidence
Heilbronn problem (Green #77 asymptotic version; Erdős #507 disk version); MathWorld; Friedman's Packing Center.

## Known partial results (per scout)
Optimal proved: n=5 (Yang et al. 1992), 6 (Dress et al. 1995), 7 (Zeng–Chen 2011), 8 (Dehbi–Zeng 2022), 9 (Sudermann-Merx 2026, Lean-verified H_9=(9√65−55)/320). n=10: Comellas–Yebra configuration matches MINLP numerical upper bound within 1.2e-4 relative, no rigorous proof. n=11 best known from AlphaEvolve (2025).

## Last known status (per scout, 2026-11-27T14:58:09+00:00)
n=10 optimality open as of Mar–Sep 2026.

## Tractability notes (per scout)
Finite-dimensional global optimization; rigorous MINLP / interval branch-and-bound with symmetry breaking (as in 2026 n=9 proof, 15 min) — n=10 may be within reach with more compute and better relaxations. Also unit-triangle version n>=9 open (arXiv:2607.15021 certifies n<=8). High tractability; competition from optimization groups.

## Scores (orchestrator, initial)
N = 4, T = 0.3
