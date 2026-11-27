# kardos-strong-6-edge-colouring-truncated-cubic

**Slug:** `kardos-strong-6-edge-colouring-truncated-cubic`  
**Source:** Onderko (ed.), Open problems of the 33rd Workshop on Cycles and Colourings (Nový Smokovec, Aug-Sep 2025), arXiv:2511.02892 (Nov 2025). https://arxiv.org/abs/2511.02892 (Problem 4.1, František Kardoš). Here T(G) is the truncation of G (each vertex replaced by a triangle); a strong edge colouring is a proper colouring of the square of the line graph.  
**Source type:** arXiv workshop open problem session (Cycles and Colourings 2025), Problem 4.1

## Exact statement (verbatim from source, as recorded by scout)

Is it true that every diamond-free claw-free cubic graph is strongly 6-edge-colorable? In other words, is it true that $\chi'_s(T(G))=6$ for every cubic graph $G$?

## Notability evidence
Posed by Kardoš at C&C 2025; builds on Lv-Li-Zhang (2022), Lin-Lin (2023, chi'_s<=7 for claw-free subcubic), Han-Cui (2023, truncated prisms). Two follow-ups in 2026.

## Known partial results (per scout)
Han-Cui (2023): truncated prisms are strongly 6-edge-colourable. Labbate et al., Strong edge-colourings of truncations of cubic graphs, arXiv:2610.41950 (2026): chi'_s(T(G))=6 whenever G is a connected simple cubic graph that is bipartite, or bridgeless and claw-free. Tanwar, arXiv:2607.23462 (Jul 2026): an 18-vertex diamond-free claw-free cubic graph H with chi'_s(H)=7; H is the truncation of a cubic MULTIgraph, so the first formulation is false.

## Last known status (per scout, 2026-11-27T14:58:09+00:00)
First formulation DISPROVED (Tanwar, Jul 2026). Tanwar states: 'The narrower version restricted to truncations of simple base graphs remains open.' i.e. is chi'_s(T(G))=6 for every simple cubic G? Open as of Nov 2026.

## Tractability notes (per scout)
Very computational: enumerate simple cubic graphs G (geng/House of Graphs) up to ~20-24 vertices, test 6-strong-edge-colourability of T(G) (3|V(G)| vertices, 4.5|V(G)| edges) by SAT. A counterexample would settle it; the existence of a multigraph counterexample makes a simple counterexample plausible (e.g. bridged G, which the positive results exclude). A proof for all bridgeless G might also be within reach by extending the 2026 arguments.

## Scores (orchestrator, initial)
N = 2, T = 0.4
