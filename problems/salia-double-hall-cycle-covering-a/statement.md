# salia-double-hall-cycle-covering-A

**Slug:** `salia-double-hall-cycle-covering-a`  
**Source:** Cameron (ed.), Problems from BCC30 (30th British Combinatorial Conference problem session, QMUL, 4 July 2024), arXiv:2409.07216 (Sep 2024). https://arxiv.org/abs/2409.07216 (Problem 30.19, Nika Salia).  
**Source type:** BCC30 problem session (arXiv), Problem 30.19

## Exact statement (verbatim from source, as recorded by scout)

Let $G$ be a bipartite graph with bipartite parts $A$ and $B$. For a subset $D$ of $A$, let $\hat N(D)$ be the set of vertices having at least two neighbours in $D$. {\bf Conjecture} Suppose that for all $D\subset A$ with $|D|\ge2$, we have $|\hat N(D)|\ge|D|$. Then $G$ contains a cycle of length $2|A|$.

## Notability evidence
Salia's conjecture; studied in Barát-Grzesik-Jung-Nagy-Pálvölgyi, The double Hall property and cycle covers in bipartite graphs (Discrete Math 2024), and Chen-Lavrov-Ma-Su-Vandenbussche, Bipartite graphs with the double Hall property (FCNT 2026, arXiv:2502.10903).

## Known partial results (per scout)
Existence of a 2-factor covering A proven (Barát et al. 2024). Kostochka et al. verified a slightly weaker-hypothesis version for |X|<=6; Chen et al. extended to |X|=7, reduced Salia's conjecture to an almost-equivalent weaker conjecture with high-degree Y-vertices, and proved it when Y-degrees are 2 or very large.

## Last known status (per scout, 2026-11-27T14:58:09+00:00)
Open as of arXiv:2502.10903v2 (Aug 2025, published 2026); no resolution found Nov 2026.

## Tractability notes (per scout)
Finite for each |A|: one can WLOG bound |B| and degrees (minimal counterexamples), making |A|=8,9 cases amenable to SAT/exhaustive search with canonical augmentation. Counterexample search plausible; a full proof seems harder but the 2-factor result plus a merging argument is a plausible route.

## Scores (orchestrator, initial)
N = 2, T = 0.25
