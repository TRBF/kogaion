# horak-rosa-extended-petersen-class-1

**Slug:** `horak-rosa-extended-petersen-class-1`  
**Source:** Onderko (ed.), Open problems of the 32nd Workshop on Cycles and Colourings (Poprad, Sept 2024), arXiv:2411.10046 (Nov 2024). https://arxiv.org/abs/2411.10046 (Conjecture 3.1, Geňa Hahn); originally Horák and Rosa, Extended Petersen graphs, Discrete Math. 299 (2005) 129-140.  
**Source type:** arXiv workshop open problem session (Cycles and Colourings 2024), Conjecture 3.1

## Exact statement (verbatim from source, as recorded by scout)

Let $n = 4k + 1$ for some integer $k \geq 1$, and let $S \subseteq \{1,2, \dots, 2k\}$ such that $|S| = k$. The extended Petersen graph $\mathrm{XP}(2n,S)$ is a graph with the vertex set $V = \mathbb{Z}_n \times \{1,2\}$, and the edge set $E = \{x_1y_1 \colon d(x_1,y_1) \in S\} \cup \{x_2y_2 \colon d(x_2,y_2) \in \overline{S} \} \cup \{x_1x_2 \colon x \in \mathbb{Z}_n\}$, where $\overline{S} = \{1, \dots, 2k \} \setminus S$ and $d(x,y) = \min\{|x-y| , n - |x-y|\}$. [...] Every extended Petersen graph, except Petersen graph itself, is of Class 1.

## Notability evidence
Conjecture from 2005 Discrete Math paper (Horák-Rosa), re-posed 2024.

## Known partial results (per scout)
Horák-Rosa (2005) presumably verified small cases (not re-checked here). The graphs are (2k+1)-regular on 2n=8k+2 vertices.

## Last known status (per scout, 2026-11-27T14:58:09+00:00)
Open per C&C 2024 list; no resolution found Nov 2026.

## Tractability notes (per scout)
Each instance finite; computational verification for k up to ~6-8 over all S via SAT edge-colouring is easy. A general proof might come from explicit colourings exploiting the circulant structure (Z_n-action), possibly via 1-factorizations of circulants + matching between layers. Moderately tractable.

## Scores (orchestrator, initial)
N = 2, T = 0.25
