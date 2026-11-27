# graham-3-coloring-plane-avoid-triangle

**Slug:** `graham-3-coloring-plane-avoid-triangle`  
**Source:** Demaine, Mitchell, O'Rourke (eds.), The Open Problems Project, Problem 58. https://topp.openproblem.net/p58 ; R. Graham, 'Open problems in Euclidean Ramsey theory' (https://mathweb.ucsd.edu/~ronspubs/10_14_euclid.pdf).  
**Source type:** TOPP Problem 58

## Exact statement (verbatim from source, as recorded by scout)

For any (planar) triangle $T$,
is there is a $3$-coloring of the (infinite)
plane with no monochromatic copy of $T$?
%Let $T$ be a triangle in the plane, with each point of the plane assigned
%a color.  
We imagine congruent copies of $T$ moved around the plane
via rigid motions, and seek a spot where $T$ is monochromatic.
$T$ is \emph{monochromatic} if its three vertices are painted the
same color, by virtue of lying on points of the plane painted that color.
Note that the coloring in the question may depend on the given triangle $T$.

## Notability evidence
Ron Graham conjecture with $50 prize; Euclidean Ramsey theory core question; 2025 ICML paper (Mundinger–Zimmer–Kiem–Spiegel–Pokutta) devoted to it.

## Known partial results (per scout)
Explicit 3-colorings avoiding T found for a large family of triangles (Aichholzer–Perz; Mundinger et al. 'Neural discovery in mathematics: do machines dream of colored planes?', arXiv 2501.18527, ICML 2025). Their numerics also give some evidence AGAINST 3 colors sufficing for certain triangles. In general only 7 colors trivially suffice (hexagonal coloring) for the triangle problem; plus results for 2-colorings (EGMRSS conjecture).

## Last known status (per scout, 2026-11-27T14:58:09+00:00)
Open as of 2025-2026.

## Tractability notes (per scout)
By compactness (de Bruijn–Erdős), a NO answer for a triangle T is witnessed by a finite point set every 3-coloring of which has a monochromatic congruent copy of T — this is a finite SAT certificate, exactly as for the Hadwiger–Nelson 5-chromatic unit-distance graphs (de Grey/Heule). For the triangles where Mundinger et al. failed to find 3-colorings, building rigid point configurations (Moser-spindle-like for triangles) and SAT-checking is a concrete, high-upside computational attack. YES answers per triangle via explicit periodic colorings.

## Scores (orchestrator, initial)
N = 3, T = 0.25
