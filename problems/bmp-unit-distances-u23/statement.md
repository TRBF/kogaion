# bmp-unit-distances-u23

**Slug:** `bmp-unit-distances-u23`  
**Source:** Brass–Moser–Pach, Research Problems in Discrete Geometry, Sec. 5.1; OEIS A186705; Alexeev–Mixon–Parshall, 'The Erdős unit distance problem for small point sets', arXiv:2412.11914  
**Source type:** BMP 5.1 / OEIS A186705

## Exact statement (verbatim from source, as recorded by scout)

The Erdős unit distance problem: the maximum number $u(n)$ of occurrences of the same distance among $n$ points in the plane. [Open target: determine $u(23)$ (bounds $64 \le u(23) \le 66$), and confirm $u(22)$.]

## Notability evidence
Erdős unit distance problem (Wikipedia); small-n values studied by Schade, Ágoston–Pálvölgyi, Alexeev–Mixon–Parshall.

## Known partial results (per scout)
u(n) exact for n<=21 (Alexeev–Mixon–Parshall 2024); u(22)<=61 with best known 60; a Sep 2026 report claims u(22)=60 (unverified source); u(23) in [64,66]; upper bounds improved through n=30.

## Last known status (per scout, 2026-11-27T14:58:09+00:00)
u(23) open; u(22) reportedly settled Sep 2026 (needs confirmation).

## Tractability notes (per scout)
Method: enumerate candidate abstract graphs avoiding known forbidden unit-distance subgraphs, then test realizability (algebraic/Gröbner, faithful embeddings). n=23 is the next step; scaling the AMP pipeline is a natural compute-heavy, finite task.

## Scores (orchestrator, initial)
N = 4, T = 0.2
